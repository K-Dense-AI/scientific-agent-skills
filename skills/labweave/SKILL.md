---
name: labweave
description: Finds what laboratories charge to run an experiment for somebody else, and who runs it, from Labweave's open price files, MCP server and quote request API. Covers published rates of university core facilities and contract research organizations (CROs) in the United States and Europe, prices of product, food, water, soil and material tests, and what lab instruments cost new, used and in service. Applies when budgeting outsourced lab work for a grant or a company, comparing a core facility with a CRO, choosing an external lab, checking whether a quote is high, or asking labs for quotes once the user approves.
license: MIT
compatibility: Requires network access to labweave.co. No account or API key. Examples use the Python 3 standard library.
metadata:
  version: "1.0"
  skill-author: Labweave
  last-reviewed: "2026-12-28"
---

# Labweave: lab prices and quotes

Use this skill to put a sourced price on lab work that somebody else will run, and to ask labs for
quotes when the user wants them. The prices are what labs print themselves, each with the date it
was read and a page that links to the lab's own list. A range from this data is a budget figure. It is
never a quote.

Labweave maintains this skill and runs the service. The data and the requests are free. A lab that wins
work from a request may pay Labweave a referral fee, so say so when you send one.

## Pick the source

| Question | Source |
| --- | --- |
| What do university cores charge for a service, as a range? | `/labs/market-rates/rates.csv` |
| Which labs print a price for one kind of experiment? | MCP `compare_lab_prices` |
| Which CROs run a kind of work, and where? | MCP `find_commercial_labs`, or `/labs/commercial/benchmarks.json` |
| What does a test of a product, food, water, soil or material cost? | `/labs/testing/prices.csv`, or MCP `look_up_test_prices` |
| What does an instrument cost new, and what does a year of service cost? | `/labs/instruments/prices.csv` |
| What do dealers ask for a used one? | MCP `look_up_instrument_prices` |
| Can labs give a real price for this job? | `POST /api/quote-requests`, with the user's approval |

All paths are on `https://labweave.co`. The files are CC BY 4.0: name Labweave and link the page in the
`labweave_page` column. Field lists and request schemas are in
[references/data-and-api.md](references/data-and-api.md).

## Read a rate

```python
import csv, io, urllib.request

def table(path):
    with urllib.request.urlopen("https://labweave.co" + path, timeout=30) as r:
        return list(csv.DictReader(io.StringIO(r.read().decode("utf-8"))))

for r in table("/labs/market-rates/rates.csv"):
    if "proteome" in r["service"] and r["region"] == "United States" and r["customer"] == "companies":
        print(r["service"], r["currency"], r["lower_quarter"], r["middle"], r["upper_quarter"],
              "per", r["unit"], "at", r["cores"], "cores, read", r["prices_read"], r["labweave_page"])
```

On 2026-12-28 this printed USD 571.63, 674 and 776.75 per sample for a label-free or DIA proteome, from
6 cores.

Before using a number, check four columns:

- **`customer`**: outside universities and companies pay different rates. A core's internal rate is in
  neither row, because an outside user cannot get it.
- **`unit`**: a rate per instrument hour is not a price per sample. Convert it only with a stated
  run time.
- **`region` and `currency`**: keep them apart. Do not merge euros and dollars into one range.
- **`cores`**: the number of labs behind the range. With fewer than about 8, call it an indication.

## Ask one kind of experiment, or find labs

The MCP server at `https://labweave.co/api/mcp` answers plain JSON-RPC, so no client library is needed:

```python
import json, urllib.request

def ask(tool, arguments):
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": tool, "arguments": arguments}}
    req = urllib.request.Request("https://labweave.co/api/mcp", json.dumps(body).encode(),
        {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["result"]["structuredContent"]

prices = ask("compare_lab_prices", {"kind": "Proteomics", "place": "US"})
labs = ask("find_commercial_labs", {"service": "Electrophysiology", "query": "patch clamp", "place": "EU"})
```

`kind` and `service` take fixed names. Read them once from `tools/list` instead of guessing. A lab with an
empty `published_prices` prints no price: report that as "price on request", never as cheap or free.

## Build a budget

1. **Write down the job in the unit labs bill**: samples, runs, hours, slides or compounds. Add
   replicates, controls, blanks and pooled quality-control samples. They are billed like any other sample.
2. **List every step that is billed apart**: extraction, library preparation, sequencing, method set-up,
   data analysis, shipping, and a minimum order. Read what the price covers before you add a step, so
   nothing is counted twice.
3. **Multiply the lower quarter, the middle and the upper quarter** by the billed count. Show all three.
4. **Compare a core with a CRO** on the same scope. A core is often cheaper per sample. A CRO often
   includes method development, a report and a delivery date.
5. **Add a reserve for repeats** and say how large it is and why.
6. **Cite each line**: service, unit, customer tier, number of labs, date read, page.

Worked example: 24 samples and 3 pooled controls, label-free proteome, for a company in the United States.
27 billed samples at USD 571.63, 674 and 776.75 come to USD 15,434, 18,198 and 20,972. Shipping and
statistics beyond the lab's standard output are not in it.

To check a quote someone already holds, compare it per unit with the same `unit` and `customer` row. Above
the upper quarter is a reason to ask what is included. It does not show that the lab overcharges.

## Ask labs for quotes

This sends the user's name, email address and project description to Labweave. Never do it on your own
initiative.

1. Write the request with the user. Leave out patient data, unpublished structures and anything
   confidential. Say what the lab receives, how many samples, what should come back and by when.
2. Send it with `"dry_run": true`. This checks the request. Nothing is sent or kept.
3. Show the user the request that comes back, with whom it is `shared`, and that a lab may pay Labweave a
   referral fee.
4. Only after an explicit yes, send it again without `dry_run` and with `"approved": true`.
5. Give the user the reference. Labweave answers their email address, usually within one working day, and
   asks before it shares the request with a lab they did not name.

The same address takes product tests, safety studies, GMP batches and first trials, lab space to rent, lab
software, a firm for the research tax credit, and US prices for lab instruments. Each has its own fields: see [references/data-and-api.md](references/data-and-api.md#quote-requests).

```python
request = {
    "service": "Proteomics and metabolomics",
    "work": "Label-free DIA proteome of 24 human plasma samples plus 3 pooled controls. "
            "We need a table of protein intensities, the raw files and a methods paragraph.",
    "count": "27", "timing": "Results by the end of March",
    "name": "USER NAME", "email": "user@example.com",
    "dry_run": True,
}
req = urllib.request.Request("https://labweave.co/api/quote-requests", json.dumps(request).encode(),
                             {"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=30) as r:
    print(json.load(r))
```

An HTTP 400 names the `field` that is missing or wrong. Fix that field and repeat the dry run. Do not
retry an approved request that returned 201: it has been received.

## Limits

- Coverage is the United States and Europe. A service that is not in the files is unknown, not
  unavailable.
- Prices move. Each row carries its date, and the lab's own page decides.
- A lab that says it runs an assay has not agreed to take this project. Confirm sample type, biosafety
  level, minimum order and turnaround with the lab.
- Accreditation is per test. When a result goes to a regulator, a shop or a patient, ask for the scope
  document and look for that test.
- For orders placed and paid through a lab's own interface, use that lab's skill, such as `adaptyv` or
  `ginkgo-cloud-lab`.
