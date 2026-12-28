# Labweave files and endpoints

Read on 2026-12-28. Base address `https://labweave.co`. No key. The current machine description is
[`/openapi.json`](https://labweave.co/openapi.json), and [`/llms.txt`](https://labweave.co/llms.txt) lists
every file.

## Files (CC BY 4.0)

### `/labs/market-rates/rates.csv`

One row per service, region and kind of customer: what university core facilities charge people from outside.

| Column | Meaning |
| --- | --- |
| `service`, `field` | The service and the group it belongs to |
| `unit` | What one price buys: sample, run, hour, slide |
| `region`, `currency` | `United States` in USD or `Europe` in EUR |
| `customer` | `other universities` or `companies` |
| `cores` | How many facilities are behind the range |
| `lower_quarter`, `middle`, `upper_quarter` | A quarter of the cores charge less than the first, half less than the second |
| `prices_read` | The date the prices were read |
| `labweave_page` | The page to cite, with every facility and a link to its own list |

### `/labs/testing/prices.csv`

One row per printed price of a test: food, supplements, cosmetics, toys, medical devices, materials,
electronics, water, soil, buildings and drug candidates.

| Column | Meaning |
| --- | --- |
| `field`, `test` | The group and the test |
| `lab`, `city`, `country` | Who prints the price |
| `service`, `covers` | The lab's own name for it, and what is included |
| `price`, `price_to`, `currency`, `per` | The price, the top of a printed range, and what it is charged by |
| `for` | `everybody`, `companies` or `homes` |
| `in_range` | `yes` when the row counts towards the range on its page. `no` marks a part of a test or a special case |
| `method`, `turnaround`, `on_top` | The method, the delivery time, and what is charged besides |
| `source`, `labweave_page` | The lab's own page, and the page to cite |

### `/labs/instruments/prices.csv`

What public buyers paid for new instruments and for a year of service. `what` says which of these a row is.
`records` is the number of purchases behind it. Used prices are not in this file: ask
`look_up_instrument_prices`.

### `/labs/commercial/benchmarks.json`

Commercial labs per kind of work: how many there are, how many print a price or a delivery time, up to six
price examples with their unit and customer tier, and a page that compares them.

## MCP server

`POST /api/mcp`, streamable HTTP, read-only. Call `tools/list` for the current names and allowed values.

| Tool | Required input | Optional |
| --- | --- | --- |
| `find_commercial_labs` | `service` | `query`, `place` |
| `compare_lab_prices` | `kind` | `place` |
| `look_up_test_prices` | `tests` | `place` |
| `look_up_instrument_prices` | `instrument` | |
| `find_research_groups` | `concepts` | `kind`, `place`, `page` |
| `list_validation_requests` | | `query` |
| `prepare_quote_request` | `service`, `brief` | `labs`, `organization`, `timing` |
| `prepare_test_request` | `tests`, `product`, `samples`, `where` | |

The two `prepare_` tools return a link to a form with the request filled in. The user checks it, adds a name
and email address and sends it. Use them when the user prefers to send it themselves.

To add the server to Claude Code:

```bash
claude mcp add --transport http labweave https://labweave.co/api/mcp
```

## Quote requests

`GET /api/quote-requests` describes every request as JSON, with an example of each and the allowed values.
`POST /api/quote-requests` takes one JSON object: one of these eight. The fields tell them apart, so do not mix them.

**An experiment**

| Field | Required | Content |
| --- | --- | --- |
| `service` | yes | One of the names the GET returns, such as `Sequencing` |
| `work` | yes | 20 to 2,500 characters: what must be done and what should come back |
| `samples`, `count`, `timing` | no | What the lab receives, how many, and when results are needed |
| `labs` | no | Up to 12 lab names. Without it, Labweave suggests up to three |

**A test of a product, material, water or soil**

| Field | Required | Content |
| --- | --- | --- |
| `product` | yes | What must be tested |
| `test` | yes | Which tests, or who asks for them |
| `samples` | yes | How many samples, and by when |
| `market` | yes | Where it will be sold or used |

**A safety study.** IND-enabling studies, and studies of chemicals and pesticides.

| Field | Required | Content |
| --- | --- | --- |
| `studies` | yes | Which studies, or what must be proven |
| `product` | yes | What the product is, in a sentence, without a structure |
| `authority` | yes | Who the studies are for, such as the FDA or the EPA |
| `timing` | no | When the reports are needed |

**A GMP batch or a first trial of a drug**

| Field | Required | Content |
| --- | --- | --- |
| `step` | yes | What is needed: a batch, a trial, or both |
| `drug` | yes | What the drug is, in a sentence, without a structure |
| `place` | yes | Where it should be done |
| `timing` | no | When it is needed |

**A lab instrument or its service, in the United States.** This request goes to GMI, a seller and repair
company, with the user's phone number. GMI answers the user itself. Say so before you send it.

| Field | Required | Content |
| --- | --- | --- |
| `want` | yes | `new`, `used` (refurbished) or `service` |
| `instruments` | yes | A list of up to 12 names from the GET |
| `details` | yes | Which model, or what it has to do, and by when |
| `state` | yes | The US state, as two letters |
| `phone` | yes | The user's phone number |

**A lab bench, a private lab room or a whole lab to rent**

| Field | Required | Content |
| --- | --- | --- |
| `city` | yes | The city or region, and the country |
| `room` | yes | A number of benches or people, or an area |
| `start` | yes | From when, and for how long if known |
| `plans` | yes | What will be done there, and what the lab must have |

**Lab software: a LIMS, a LIS or a lab notebook**

| Field | Required | Content |
| --- | --- | --- |
| `lab_type` | yes | One of the names the GET returns, such as `clinical` |
| `must_do` | yes | What the software must do, in a sentence or two |
| `users` | yes | How many people will use it |
| `lab_place` | yes | The city and country of the lab |
| `uses_now` | no | What the lab uses now |

**A firm that claims the research tax credit on lab bills**

| Field | Required | Content |
| --- | --- | --- |
| `research` | yes | What the labs did for the company, in a sentence |
| `lab_spend` | yes | About how much it paid them, and in which year |
| `tax_country` | yes | Where the company pays tax. In the US, the state as well |

**In all eight**

| Field | Required | Content |
| --- | --- | --- |
| `name`, `email` | yes | The person who wants the prices |
| `organization` | yes, except for an experiment | Company or university. `household` will do for a test at home |
| `dry_run` | no | `true` checks the request and keeps nothing |
| `approved` | to send | `true` once that person has read the request and asked for it to be sent |

| Status | Meaning |
| --- | --- |
| 200 | Checked. Nothing was sent or kept |
| 201 | Received. The answer holds the reference |
| 400 | Something is missing or wrong. `field` names it |
| 429 | Too many requests from this address. Wait an hour |
