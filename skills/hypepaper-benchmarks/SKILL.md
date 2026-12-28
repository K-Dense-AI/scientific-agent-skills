---
name: hypepaper-benchmarks
description: Looks up the best reported results on AI and computer science benchmarks, and the papers behind them, from the public HypePaper API. Use when someone asks what is state of the art on a dataset, which baselines to compare against, how results on a benchmark moved by year, or for the code and summary of an arXiv paper.
license: MIT
compatibility: Requires internet access to api.hypepaper.app. The JSON endpoints need no account or API key. The optional remote MCP server needs a HypePaper account.
metadata:
  version: "1.0"
  skill-author: HypePaper
  website: https://hypepaper.app/docs/mcp
  last-reviewed: "2026-12-26"
---

# HypePaper Benchmarks

## When to use

Use this skill to find reported results on a machine learning benchmark, choose
baselines for an experiment, or open the paper and code behind a number. HypePaper
reads results out of the tables in papers and links each one to its paper.

It covers AI and computer science. For biomedical or general literature search,
use `paper-lookup` instead.

## Endpoints

Base URL: `https://api.hypepaper.app/api/v1`. All four are read-only `GET` requests
that return JSON. They are rate-limited per client, so request only what you need
and wait before retrying after an HTTP 429.

| Request | Returns |
| --- | --- |
| `/datasets?q=<name>&sort=papers&limit=5` | Benchmarks whose name contains `q`, with the `key` the next request needs |
| `/datasets/<key>/summary` | The top rows for each metric, and the best value by year in `progress` |
| `/papers/public/<id>` | One paper by arXiv id or HypePaper UUID: abstract, summary, code link |
| `/papers/trending?window=week&limit=20` | Papers gaining attention; `window` is `week`, `month`, `year`, or `all` |

## Workflow

1. **Find the benchmark key.** Search by name. Related benchmarks are separate
   entries (LIBERO-Goal and LIBERO-Object, for example), so pick the one the
   question is about, or ask.
2. **Read the summary.** Each entry in `metrics` is one board: a metric together
   with the `condition` it was measured under. Compare rows inside one board only.
3. **Check how far the board can be trusted**, using the fields below.
4. **Open the source paper** at `source_url` and confirm the number, split, and
   setting in its table before citing it or using it as a baseline. For a `cited`
   row, open the paper in `reported_in`: that is where the number was printed. Papers
   outside arXiv have no link here; find them by `doi` or title. If you cannot open
   the paper, do not use its number.
5. **Report** the value with its metric, condition, method, and paper link.

```python
import json
import urllib.parse
import urllib.request

BASE = "https://api.hypepaper.app/api/v1"


def get(path, **params):
    query = "?" + urllib.parse.urlencode(params) if params else ""
    request = urllib.request.Request(
        BASE + path + query, headers={"User-Agent": "hypepaper-benchmarks-skill/1.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


for item in get("/datasets", q="imagenet", sort="papers", limit=5)["items"]:
    print(item["key"], item["name"], item["papers_total"])

summary = get("/datasets/imagenet/summary")
if summary["papers_total"] == 0:
    raise SystemExit("No such benchmark: search for the key first.")

for board in summary["metrics"][:3]:
    status = "unverified" if board["leader_unverified"] else "reviewed"
    print(f"\n{board['metric']} ({status})")
    for row in board["rows"][:5]:
        printed_in = (row["reported_in"] or {}).get("arxiv_url") or row["source_url"]
        print(row["value"], row["method"], row["source_kind"], printed_in or "no source link")
```

## Reading a board

| Field | Meaning |
| --- | --- |
| `higher_is_better` | The direction of the metric. Do not assume it. |
| `condition` | The split or setting shared by the rows, or `null` when it is unknown |
| `unreviewed` | `true`: nobody has checked which task or split these rows belong to |
| `leader_unverified` | `true`: the first row has not been checked as comparable. Do not call it state of the art. |
| `source_kind` | `self`: from the method's own paper. `cited`: another paper reports it; see `reported_in`. `leaderboard` or `model_card`: from an official page; see `source`. |

## Limits

- Results are read from paper tables by software. Some are misread: a wrong column,
  split, or variant. Step 4 is required, not optional.
- "Best" means the best result HypePaper has read, not the best that exists. Say so
  in the answer, and give the date you looked it up.
- An unknown key returns HTTP 200 with `papers_total: 0`, not a 404. An unknown paper
  returns 404. In both cases report that no record was found; do not fill the gap from
  memory.
- `quick_summary`, `key_ideas`, and `analysis_preview` are written by a language model
  from the paper's text. Quote the paper, not the summary.

## Optional: MCP server

For paper search, citations, similar papers, and authors, HypePaper also runs a remote
MCP server at `https://api.hypepaper.app/api/v1/mcp/oauth` (Streamable HTTP). The host
opens a sign-in page and the user approves access. Tool calls use credits from the
user's plan; a free plan is available. Follow the
[setup guide](https://hypepaper.app/docs/mcp), and list the server's tools before
calling them.

## References

- [HypePaper MCP and API guide](https://hypepaper.app/docs/mcp)
- [Machine-readable site guide](https://hypepaper.app/llms.txt)
- [Benchmark index](https://hypepaper.app/datasets)
