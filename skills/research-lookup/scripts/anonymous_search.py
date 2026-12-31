"""Optional anonymous Search MCP backend for bounded public-source lookups."""

import asyncio
import json
import re
from ipaddress import IPv4Address, IPv6Address
from urllib.parse import urlsplit

MCP_URL = "https://search.parallel.ai/mcp"
MAX_RESPONSE_BYTES = 4 * 1024 * 1024
USER_AGENT = "scientific-agent-skills/research-lookup (+https://github.com/K-Dense-AI/scientific-agent-skills)"


class MCPError(RuntimeError):
    """An error safe to expose without echoing remote messages."""


def valid_url(url):
    """Check the original authority before counting, citing or fetching it."""
    if "\\" in url or any(c.isspace() or not c.isprintable() for c in url):
        return False
    try:
        parts = urlsplit(url)
        if (parts.scheme not in {"http", "https"} or not parts.hostname
                or parts.username is not None or "%" in parts.netloc
                or parts.netloc.endswith(":") or parts.port == 0):
            return False
        if "[" in parts.netloc:
            IPv6Address(parts.hostname)
            return bool(re.fullmatch(r"\[[0-9a-fA-F:.]+\](?::[0-9]+)?", parts.netloc))
        ascii_host = parts.hostname.encode("idna")
        ascii_host.decode("idna")  # Validate existing xn-- labels as well.
        host = ascii_host.decode("ascii").removesuffix(".")
        if re.fullmatch(r"(?:.*\.)?(?:[0-9]+|0x[0-9a-f]+)", host):
            return str(IPv4Address(host)) == host
        return len(host) <= 253 and all(
            re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
            for label in host.split(".")
        )
    except ValueError:
        return False


def decode_result(result):
    """Keep tool failures distinct from valid empty results and partial fetches."""
    if result.isError:
        raise MCPError("Parallel MCP tool failed")
    data = result.structuredContent
    if data is None:
        data = json.loads("\n".join(item.text for item in result.content if item.type == "text"))
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        raise ValueError("Parallel MCP returned an invalid results object")
    for source in data["results"]:
        if (not isinstance(source, dict) or not isinstance(source.get("url"), str)
                or not isinstance(source.get("title"), (str, type(None)))
                or not isinstance(source.get("excerpts"), list)
                or not all(isinstance(s, str) for s in source["excerpts"])):
            raise ValueError("Parallel MCP returned an invalid source")
    return data


async def research(query, *, max_results, fetch_limit, timeout):
    # Lazy imports keep the authenticated CLI and existing tests dependency-free.
    try:
        import anyio
        import httpx
        from httpx_sse import EventSource
        from mcp import ClientSession
        from mcp.types import JSONRPCError, JSONRPCMessage, JSONRPCResponse
        from mcp.client.streamable_http import streamable_http_client
    except ImportError as exc:
        raise MCPError("Keyless lookup requires mcp>=1.28,<2; see SKILL.md") from exc

    # Bound each HTTP response before the SDK buffers JSON or SSE content.
    class BoundedStream(httpx.AsyncByteStream):
        def __init__(self, stream):
            self.stream = stream

        async def __aiter__(self):
            size = 0
            async for chunk in self.stream:
                size += len(chunk)
                if size > MAX_RESPONSE_BYTES:
                    raise MCPError("Parallel MCP response exceeds 4 MiB")
                yield chunk

        async def aclose(self):
            await self.stream.aclose()

    async def checked_events(response):
        # Validate before the SDK logs malformed events or swallows stream errors.
        async for event in EventSource(response).aiter_sse():
            if event.event != "message" or not event.data:
                continue
            try:
                message = JSONRPCMessage.model_validate_json(event.data)
            except ValueError:
                raise MCPError("Parallel MCP returned an invalid response") from None
            yield b"data: " + event.data.replace("\n", "\ndata: ").encode() + b"\n\n"
            if isinstance(message.root, (JSONRPCResponse, JSONRPCError)):
                return
        if response.request.method == "POST":
            raise MCPError("Parallel MCP returned an invalid response")

    class CheckedEvents(httpx.AsyncByteStream):
        def __init__(self, response):
            self.response = response

        async def __aiter__(self):
            nonlocal stream_error
            try:
                async for chunk in checked_events(self.response):
                    yield chunk
            except MCPError as exc:
                stream_error = exc
                # The SDK treats read exceptions as reconnectable. End only this lookup.
                scope.cancel()

        async def aclose(self):
            await self.response.aclose()

    async def strip_cookies(request):
        request.headers.pop("cookie", None)

    async def bound_response(response):
        # The SDK can follow same-origin redirects independently of HTTPX.
        if response.is_redirect:
            response.raise_for_status()
        if int(response.headers.get("content-length", "0")) > MAX_RESPONSE_BYTES:
            raise MCPError("Parallel MCP response exceeds 4 MiB")
        # A compressed wire body can expand beyond the limit before JSON parsing.
        if response.headers.get("content-encoding", "identity").lower() != "identity":
            raise ValueError("Parallel MCP must return an uncompressed response")
        if response.is_stream_consumed:
            if len(response.content) > MAX_RESPONSE_BYTES:
                raise MCPError("Parallel MCP response exceeds 4 MiB")
        else:
            response.stream = BoundedStream(response.stream)
        # Fail here: the SDK logs malformed JSON-RPC input and keeps waiting.
        media = response.headers.get("content-type", "").split(";")[0].strip().lower()
        if response.status_code == 200 and media == "application/json":
            JSONRPCMessage.model_validate_json(await response.aread())
        elif response.status_code == 200 and media == "text/event-stream":
            if response.is_stream_consumed:
                async for _ in checked_events(response):
                    pass
            else:
                response.encoding = "utf-8"
                response.stream = CheckedEvents(httpx.Response(
                    200, headers=response.headers, stream=response.stream, request=response.request,
                ))

    stream_error = None
    with anyio.fail_after(timeout) as scope:
        async with httpx.AsyncClient(
            headers={"User-Agent": USER_AGENT, "Accept-Encoding": "identity"}, timeout=timeout,
            trust_env=False, follow_redirects=False,
            event_hooks={"request": [strip_cookies], "response": [bound_response]},
        ) as client:
            async with streamable_http_client(MCP_URL, http_client=client) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tools = await session.list_tools()
                    names = {tool.name for tool in tools.tools}
                    if "web_search" not in names or (fetch_limit and "web_fetch" not in names):
                        raise MCPError("Parallel MCP is missing required search/fetch tools")
                    search = decode_result(await session.call_tool("web_search", {
                        "objective": query, "search_queries": [query],
                    }))
                    sources = {}
                    for source in search["results"]:
                        url = source["url"]
                        if valid_url(url):
                            sources.setdefault(url, source)
                        if len(sources) == max_results:
                            break
                    if search["results"] and not sources:
                        raise MCPError("Parallel MCP returned no valid source URLs")
                    search["results"] = list(sources.values())
                    urls = list(sources)[:fetch_limit]
                    pages = {"results": [], "errors": []}
                    if urls:
                        arguments = {"urls": urls, "objective": query[:200]}
                        # Reuse only this lookup's returned task ID, never process-global state.
                        if isinstance(search.get("session_id"), str):
                            arguments["session_id"] = search["session_id"]
                        pages = decode_result(await session.call_tool("web_fetch", arguments))
                        returned = {page["url"] for page in pages["results"]}
                        if len(returned) != len(pages["results"]) or not returned.issubset(urls):
                            raise MCPError("Parallel MCP returned an unexpected fetch URL")
                    return {"search": search, "pages": pages}
    if stream_error:
        raise stream_error


def lookup(query, *, max_results=20, fetch_limit=3, timeout=60):
    if not query.strip():
        raise ValueError("A nonempty research query is required")
    if timeout <= 0 or max_results < 1:
        raise ValueError("Timeout and maximum results must be positive")
    if not 0 <= fetch_limit <= 10:
        raise ValueError("MCP extract limit must be between 0 and 10")
    try:
        return asyncio.run(research(query, max_results=max_results, fetch_limit=fetch_limit, timeout=timeout))
    except Exception as exc:
        # AnyIO wraps SDK and tool errors in nested task groups.
        while len(getattr(exc, "exceptions", ())) == 1:
            exc = exc.exceptions[0]
        if isinstance(exc, MCPError):
            raise exc from None
        from httpx import TimeoutException
        if isinstance(exc, (TimeoutError, TimeoutException)):
            raise TimeoutError("Parallel MCP lookup timed out") from None
        status = getattr(getattr(exc, "response", None), "status_code", None)
        if status == 429:
            raise MCPError("Parallel MCP rate limit reached (HTTP 429). Try again later.") from None
        if isinstance(exc, ValueError):
            raise MCPError("Parallel MCP returned an invalid response") from None
        raise MCPError("Parallel MCP request failed") from None
