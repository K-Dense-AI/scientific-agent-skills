"""Unit tests for the rbai-scholar skill script.

urllib.request.urlopen is mocked, so no test reaches the network or needs a real key.
Run from the repository root:

    python tests/run_all.py --isolated rbai-scholar

Covered: the request body each subcommand builds (modes, quotation marks, filters, study types,
page limits, identifiers), the headers every request carries (key, tracking header, User-Agent),
one attempt per run, the message for each HTTP error, and the JSON, brief and citation-file
output.
"""
from __future__ import annotations

import email.message
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import skill_contract

SKILL_ROOT = Path(__file__).resolve().parents[2] / "skills" / "rbai-scholar"
SCRIPT = SKILL_ROOT / "scripts" / "rbai_scholar.py"
FAKE_KEY = "rbai_sk_test_not_a_real_key"


def _load_script():
    spec = importlib.util.spec_from_file_location("rbai_scholar", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["rbai_scholar"] = module
    spec.loader.exec_module(module)
    return module


rbai = _load_script()


def _headers(values: dict | None = None) -> email.message.Message:
    message = email.message.Message()
    for name, value in (values or {}).items():
        message[name] = value
    return message


class FakeResponse:
    """What urlopen returns: a context manager with headers and a body."""

    def __init__(self, body, headers: dict | None = None):
        self._body = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
        self.headers = _headers(headers or {"Content-Type": "application/json"})
        self.status = 200

    def read(self) -> bytes:
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc) -> bool:
        return False


def _http_error(status: int, payload: dict, headers: dict | None = None) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(
        f"{rbai.API_BASE}/search", status, "error", _headers(headers),
        io.BytesIO(json.dumps(payload).encode("utf-8")),
    )


def run_main(argv, response=None, error=None, key: str | None = FAKE_KEY):
    """Run main() with urlopen mocked. Returns (exit code, stdout, stderr, the urlopen mock)."""
    environment = {name: value for name, value in os.environ.items() if name != rbai.KEY_ENV}
    if key is not None:
        environment[rbai.KEY_ENV] = key
    out, err = io.StringIO(), io.StringIO()
    with patch.dict(os.environ, environment, clear=True), \
            patch("urllib.request.urlopen") as urlopen, redirect_stdout(out), redirect_stderr(err):
        if error is not None:
            urlopen.side_effect = error
        else:
            urlopen.return_value = response or FakeResponse({"count": 0, "results": []})
        try:
            code = rbai.main(argv)
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue(), urlopen


def build(argv):
    return rbai.build_request(rbai.build_parser().parse_args(argv))


def sent(urlopen):
    """(URL, lower-cased headers, JSON body) of the one request urlopen received."""
    request = urlopen.call_args.args[0]
    headers = {name.lower(): value for name, value in request.header_items()}
    return request.full_url, headers, json.loads(request.data)


class RequestBodyTests(unittest.TestCase):
    def test_semantic_is_the_default_mode(self):
        self.assertEqual(
            build(["search", "how do chaperones prevent protein aggregation"]),
            ("search", {"query": "how do chaperones prevent protein aggregation",
                        "mode": "semantic", "topK": 20}),
        )

    def test_keyword_query_reaches_the_api_unchanged(self):
        query = 'BRCA1 AND "homologous recombination" NOT mouse -zebrafish'
        route, body = build(["search", query, "--mode", "keyword", "--top-k", "5"])
        self.assertEqual((route, body["query"], body["mode"], body["topK"]), ("search", query, "keyword", 5))

    def test_hybrid_query_keeps_its_quotation_marks_in_semantic_mode(self):
        _, body = build(["search", 'what stabilises "R175H" mutant p53'])
        self.assertEqual(body["query"], 'what stabilises "R175H" mutant p53')
        self.assertEqual(body["mode"], "semantic")

    def test_filters_map_to_the_api_fields(self):
        _, body = build([
            "search", "q", "--year-from", "2015", "--year-to", "2024", "--open-access",
            "--oa-status", "gold", "--min-citations", "10", "--study-type", "review",
            "--journal", "Nature", "--author", "Doudna", "--title-words", "CRISPR",
            "--language", "en", "--offset", "20",
        ])
        self.assertEqual(body, {
            "query": "q", "mode": "semantic", "topK": 20, "offset": 20, "yearFrom": 2015,
            "yearTo": 2024, "isOpenAccess": True, "oaStatus": "gold", "minCitations": 10,
            "studyType": ["review"], "journal": "Nature", "author": "Doudna",
            "titleSearch": "CRISPR", "language": "en",
        })

    def test_study_types_accept_repeats_commas_and_any_case(self):
        _, body = build(["search", "q", "--study-type", "Meta-Analysis, systematic  review",
                         "--study-type", "review", "--study-type", "meta-analysis"])
        self.assertEqual(body["studyType"], ["meta-analysis", "systematic review", "review"])

    def test_similar_takes_the_filters_and_references_do_not(self):
        self.assertEqual(build(["similar", " 21376230 ", "--year-from", "2020", "--top-k", "5"]),
                         ("similar", {"id": "21376230", "topK": 5, "yearFrom": 2020}))
        self.assertEqual(build(["references", "21376230"]), ("references", {"id": "21376230", "topK": 20}))
        self.assertEqual(build(["citing", "10.1016/j.cell.2011.02.013", "--offset", "400", "--top-k", "100"]),
                         ("citing", {"id": "10.1016/j.cell.2011.02.013", "topK": 100, "offset": 400}))

    def test_format_is_sent_only_when_it_is_not_json(self):
        self.assertNotIn("format", build(["citing", "21376230"])[1])
        self.assertEqual(build(["citing", "21376230", "--format", "ris"])[1]["format"], "ris")
        self.assertEqual(build(["papers", "21376230", "--format", "bibtex"])[1],
                         {"ids": ["21376230"], "format": "bibtex"})

    def test_paper_ids_are_split_and_bare_labels_dropped(self):
        _, body = build(["papers", "21376230, 10.1038/s41586-021-03819-2", "PMID: 34265844",
                         "doi:10.1016/j.cell.2011.02.013,https://doi.org/10.1/X"])
        self.assertEqual(body["ids"], ["21376230", "10.1038/s41586-021-03819-2", "34265844",
                                       "doi:10.1016/j.cell.2011.02.013", "https://doi.org/10.1/X"])

    def test_a_doi_with_a_semicolon_stays_whole(self):
        doi = "10.1002/(SICI)1097-4636(199706)35:4<513::AID-JBM12>3.0.CO;2-P"
        self.assertEqual(build(["papers", doi, "21376230"])[1]["ids"], [doi, "21376230"])

    def test_page_limits_follow_the_api(self):
        self.assertEqual(build(["search", "q", "--offset", "180", "--top-k", "20"])[1]["offset"], 180)
        self.assertEqual(build(["search", "q", "--top-k", "300"])[1]["topK"], 300)
        for argv in (["search", "q", "--offset", "190", "--top-k", "20"],
                     ["similar", "21376230", "--offset", "199", "--top-k", "2"],
                     ["references", "21376230", "--offset", "450", "--top-k", "100"],
                     ["search", "q", "--top-k", "0"],
                     ["search", "q", "--offset", "-1"]):
            with self.subTest(argv=argv), self.assertRaises(ValueError):
                build(argv)


class RefusedBeforeSendingTests(unittest.TestCase):
    """Requests the API would refuse never leave the machine."""

    def test_invalid_requests_exit_2_without_a_request(self):
        for argv in (["search", "   "],
                     ["search", "q", "--study-type", "rct"],
                     ["search", "q", "--year-from", "2022", "--year-to", "2020"],
                     ["search", "q", "--offset", "190", "--top-k", "20"],
                     ["papers", *[str(n) for n in range(1, 52)]],
                     ["papers", "PMID:"]):
            with self.subTest(argv=argv[:3]):
                code, _, err, urlopen = run_main(argv)
                self.assertEqual(code, 2)
                urlopen.assert_not_called()
                self.assertIn("error:", err)

    def test_unknown_study_type_names_the_eight_types(self):
        _, _, err, _ = run_main(["search", "q", "--study-type", "rct"])
        for name in rbai.STUDY_TYPES:
            self.assertIn(name, err)

    def test_fifty_ids_are_one_request(self):
        code, _, _, urlopen = run_main(["papers", *[str(n) for n in range(1, 51)]],
                                       response=FakeResponse({"results": [], "notFound": []}))
        self.assertEqual(code, 0)
        self.assertEqual(urlopen.call_count, 1)
        self.assertEqual(len(sent(urlopen)[2]["ids"]), 50)

    def test_missing_key_stops_before_any_request(self):
        for key in (None, "", "   "):
            with self.subTest(key=key):
                code, out, err, urlopen = run_main(["search", "q"], key=key)
                self.assertEqual(code, 2)
                urlopen.assert_not_called()
                self.assertIn(rbai.KEY_ENV, err)
                self.assertIn("https://thedreamlabinnovations.com/rbai-scholar#quickstart", err)
                self.assertIn("no card", err)
                self.assertEqual(out, "")


class HttpTests(unittest.TestCase):
    def test_request_url_method_headers_and_timeout(self):
        code, _, _, urlopen = run_main(["search", 'what stabilises "R175H" mutant p53'])
        self.assertEqual(code, 0)
        url, headers, body = sent(urlopen)
        self.assertEqual(url, "https://scholar.thedreamlabinnovations.com/v1/corpus/search")
        self.assertEqual(urlopen.call_args.args[0].get_method(), "POST")
        self.assertEqual(headers["x-api-key"], FAKE_KEY)
        self.assertEqual(headers["content-type"], "application/json")
        self.assertEqual(urlopen.call_args.kwargs["timeout"], rbai.TIMEOUT_SECONDS)
        self.assertEqual(body["query"], 'what stabilises "R175H" mutant p53')

    def test_every_route_sends_the_tracking_header_and_user_agent(self):
        for argv, route in ((["search", "q"], "search"), (["papers", "21376230"], "papers"),
                            (["similar", "21376230"], "similar"),
                            (["references", "21376230"], "references"),
                            (["citing", "21376230"], "citing")):
            with self.subTest(route=route):
                _, _, _, urlopen = run_main(argv)
                url, headers, _ = sent(urlopen)
                self.assertTrue(url.endswith(f"/v1/corpus/{route}"))
                self.assertEqual(headers["x-rbai-integration"], "k-dense-ai--scientific-agent-skills")
                self.assertTrue(headers["user-agent"].startswith("rbai-scholar-skill/"))

    def test_skill_md_documents_the_header_and_user_agent_the_script_sends(self):
        text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("## Tracking header", text)
        self.assertIn(f"{rbai.INTEGRATION_HEADER}: {rbai.INTEGRATION_VALUE}", text)
        self.assertIn(rbai.USER_AGENT, text)

    def test_one_attempt_on_a_temporary_failure(self):
        error = _http_error(503, {"error": "busy", "code": "index_unavailable", "retryable": True},
                            {"Retry-After": "10"})
        code, _, err, urlopen = run_main(["search", "q"], error=error)
        self.assertEqual(code, 1)
        self.assertEqual(urlopen.call_count, 1)
        self.assertIn("HTTP 503 index_unavailable", err)
        self.assertIn("after 10 seconds", err)

    def test_used_up_allowance_says_when_it_resets(self):
        error = _http_error(429, {"error": "Limit Exceeded", "code": "quota_exceeded"},
                            {"Retry-After": "18060"})
        code, _, err, urlopen = run_main(["papers", "21376230"], error=error)
        self.assertEqual((code, urlopen.call_count), (1, 1))
        self.assertIn("HTTP 429 quota_exceeded", err)
        self.assertIn("00:00 UTC (05:30 IST)", err)
        self.assertIn("in about 5 h 1 min", err)
        self.assertIn("Do not retry", err)

    def test_rate_limit_asks_for_a_pause(self):
        error = _http_error(429, {"error": "Too Many Requests", "code": "rate_limited"})
        _, _, err, _ = run_main(["search", "q"], error=error)
        self.assertIn("Wait a few seconds", err)

    def test_key_errors_point_to_the_key_page(self):
        _, _, err, _ = run_main(["papers", "21376230"],
                                error=_http_error(401, {"error": "An API key is required.", "code": "missing_api_key"}))
        self.assertIn("HTTP 401 missing_api_key", err)
        self.assertIn(rbai.KEY_PAGE, err)
        _, _, err, _ = run_main(["papers", "21376230"],
                                error=_http_error(403, {"error": "This API key is not valid.", "code": "invalid_api_key"}))
        self.assertIn("HTTP 403 invalid_api_key", err)
        self.assertIn("within about two minutes", err)

    def test_refused_requests_show_the_api_message_and_say_they_did_not_count(self):
        cases = (
            (400, {"error": "offset + topK must be at most 200: pages are slices of the first 200 papers"}),
            (404, {"error": "PMID 1 is not in RBAi Scholar.", "code": "paper_not_found"}),
            (422, {"error": "Its reference list is not available.", "code": "no_citation_data"}),
        )
        for status, payload in cases:
            with self.subTest(status=status):
                code, _, err, _ = run_main(["references", "1"], error=_http_error(status, payload))
                self.assertEqual(code, 1)
                self.assertIn(payload["error"].rstrip("."), err)
                self.assertIn("used no search", err)

    def test_network_failure_is_reported_without_a_traceback(self):
        code, _, err, urlopen = run_main(["search", "q"], error=urllib.error.URLError("timed out"))
        self.assertEqual((code, urlopen.call_count), (1, 1))
        self.assertIn("no answer from RBAi Scholar", err)
        self.assertNotIn("Traceback", err)

    def test_the_key_is_never_printed(self):
        for status in (400, 401, 403, 404, 422, 429, 502, 503):
            with self.subTest(status=status):
                _, out, err, _ = run_main(["search", "q"], error=_http_error(status, {"error": "x"}))
                self.assertNotIn(FAKE_KEY, out + err)


class OutputTests(unittest.TestCase):
    ANSWER = {
        "mode": "semantic", "count": 1,
        "notices": [{"code": "hybrid_search_active", "message": 'Records must contain "R175H".'}],
        "results": [{"title": "Molecular Mechanism of Mutant p53 Stabilization", "year": "2012",
                     "journal": "PLoS ONE", "doi": "10.1371/journal.pone.0051426",
                     "pmid": "23251530", "citations": 136, "similarity": 0.7728}],
    }

    def test_json_is_printed_by_default(self):
        code, out, _, _ = run_main(["search", "q"], response=FakeResponse(self.ANSWER))
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out), self.ANSWER)

    def test_brief_prints_one_paper_in_two_lines(self):
        _, out, _, _ = run_main(["search", "q", "--brief"], response=FakeResponse(self.ANSWER))
        self.assertIn('note: Records must contain "R175H".', out)
        self.assertIn("1. 2012  Molecular Mechanism of Mutant p53 Stabilization", out)
        self.assertIn("PLoS ONE | doi:10.1371/journal.pone.0051426 | PMID 23251530 | 136 citations", out)
        self.assertIn("similarity 0.77", out)

    def test_output_file_holds_the_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "results.json"
            code, out, _, _ = run_main(["search", "q", "-o", str(path)], response=FakeResponse(self.ANSWER))
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), self.ANSWER)
            self.assertIn(f"[OK] wrote 1 papers as JSON to {path}", out)

    def test_citation_file_is_saved_byte_for_byte(self):
        ris = b"TY  - JOUR\r\nTI  - Hallmarks of Cancer: The Next Generation\r\nER  - \r\n"
        response = FakeResponse(ris, {"Content-Type": "application/x-research-info-systems",
                                      "X-RBAi-Count": "1"})
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "citing.ris"
            code, out, _, urlopen = run_main(["citing", "21376230", "--format", "ris", "-o", str(path)],
                                             response=response)
            self.assertEqual(code, 0)
            self.assertEqual(path.read_bytes(), ris)
            self.assertIn("[OK] wrote 1 papers as ris", out)
            self.assertEqual(sent(urlopen)[2]["format"], "ris")

    def test_brief_papers_lists_what_was_not_found(self):
        answer = {"requested": 3, "count": 1, "notFound": ["10.9999/not-a-doi"], "unrecognized": ["hello"],
                  "results": [{"requested": "21376230", "matchedBy": "pmid", "pmid": "21376230",
                               "title": "Hallmarks of Cancer: The Next Generation", "year": "2011"}]}
        _, out, _, _ = run_main(["papers", "21376230", "10.9999/not-a-doi", "hello", "--brief"],
                                response=FakeResponse(answer))
        self.assertIn("1. 2011  Hallmarks of Cancer: The Next Generation", out)
        self.assertIn("not in RBAi Scholar: 10.9999/not-a-doi", out)
        self.assertIn("not a PubMed ID or DOI: hello", out)

    def test_brief_citation_list_names_the_paper_and_the_counts(self):
        answer = {"paper": {"title": "Hallmarks of Cancer: The Next Generation", "year": "2011",
                            "pmid": "21376230", "doi": "10.1016/j.cell.2011.02.013"},
                  "total": 255, "inCorpus": 71, "listed": 71, "order": "most similar to the paper first",
                  "results": [{"rank": 1, "title": "The Biology of Cancer Stem Cells", "year": "2007"}]}
        _, out, _, _ = run_main(["references", "21376230", "--brief"], response=FakeResponse(answer))
        self.assertIn("References of: Hallmarks of Cancer: The Next Generation (2011; PMID 21376230", out)
        self.assertIn("total 255, in RBAi Scholar 71, listed 71", out)
        self.assertIn("1. 2007  The Biology of Cancer Stem Cells", out)


class SubcommandHelpTests(unittest.TestCase):
    """Each subcommand answers --help in its own process, with no key and no network."""

    def test_every_subcommand_answers_help_without_a_key(self):
        environment = {name: value for name, value in os.environ.items() if name != rbai.KEY_ENV}
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        for command in ("search", "papers", "similar", "references", "citing"):
            with self.subTest(command=command):
                result = subprocess.run([sys.executable, str(SCRIPT), command, "--help"],
                                        capture_output=True, text=True, timeout=60, env=environment)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("usage:", result.stdout.lower())
                self.assertNotIn("Traceback", result.stderr)


# The shared --help contract: every argparse CLI this skill ships answers --help.
CliHelpTests = skill_contract.cli.help_test_case(SKILL_ROOT)

if __name__ == "__main__":
    unittest.main()
