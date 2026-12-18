# RBAi Scholar REST API

Read this file when calling the API directly, with curl or from code in another language. The
script `scripts/rbai_scholar.py` already does all of this.

Base URL: `https://scholar.thedreamlabinnovations.com/v1/corpus`. Every route below is a `POST`
with a JSON body. The service's own reference is
https://github.com/Insightwithhari/rbai-scholar/blob/main/docs/api.md, and its search guide is
https://thedreamlabinnovations.com/query-syntax.

## Key and headers

Send the key in either header:

```text
x-api-key: rbai_sk_...
Authorization: Bearer rbai_sk_...
```

Keys are free at https://thedreamlabinnovations.com/rbai-scholar#quickstart, and a new key starts
working within about two minutes. Without a key, `/search` allows 10 searches a day per address,
and the other routes answer 401.

A workflow built on this skill should also send the tracking header
`x-rbai-integration: k-dense-ai--scientific-agent-skills`, as the script does.

```bash
curl -s https://scholar.thedreamlabinnovations.com/v1/corpus/search \
  -H 'Content-Type: application/json' \
  -H "x-api-key: $RBAI_SCHOLAR_KEY" \
  -H 'x-rbai-integration: k-dense-ai--scientific-agent-skills' \
  -d '{"query": "what stabilises \"R175H\" mutant p53", "topK": 5}'
```

## What counts against the allowance

Each request answered with HTTP 200 uses one search of the key's daily allowance, on any of the
five routes: 20 a day on a free key and 500 on Pro, reset at 00:00 UTC (05:30 IST).

- A `/papers` request of up to 50 identifiers is one search.
- Each page (`offset`) is one search. A search with no results counts, and so does a page past
  the last result, which comes back empty.
- `format` costs nothing extra.
- Refused requests (400, 404, 422) don't count.

## POST /search

| Field | Type | Notes |
|---|---|---|
| `query` | string | required: a question (semantic) or terms (keyword) |
| `mode` | string | `semantic` (default) or `keyword` |
| `topK` | integer | papers to return, default 20 |
| `offset` | integer | skip this many ranked papers, and with an offset, `offset` + `topK` is at most 200 |
| `format` | string | `json` (default), `ris` or `bibtex` |
| `yearFrom`, `yearTo` | integer | first-published year, inclusive |
| `studyType` | string or array | one or more PubMed types (below), and a paper of any of them matches |
| `isOpenAccess` | boolean | open-access papers only |
| `oaStatus` | string | OpenAlex open-access status, such as `gold`, `green`, `bronze` or `closed` |
| `minCitations` | integer | at least this many citations |
| `journal`, `author`, `titleSearch` | string | whole words, in any case |
| `language` | string | such as `en` |
| `doi`, `pmid` | string | one exact paper |
| `type` | string | OpenAlex's work type, such as `article` or `review`. It is not a study design, so use `studyType` for those |

The study types are `randomized controlled trial`, `clinical trial`, `meta-analysis`,
`systematic review`, `review`, `practice guideline`, `case report` and `observational study`.
A type includes its narrower ones, as in PubMed, and only papers with a PubMed ID have types.

Semantic mode matches by meaning. A semantic query with quoted terms is a hybrid search: every
quoted term is required, and the rest is matched by meaning. Keyword mode matches exact terms in
titles and abstracts: bare terms are combined with AND, `OR` joins alternatives, `NOT term` or
`-term` excludes, and `"quoted words"` must be adjacent. Neither mode supports parentheses.

The answer:

| Field | Meaning |
|---|---|
| `results` | the ranked papers |
| `count` | how many papers came back |
| `mode`, `topK`, `offset` | the request as read |
| `notices` | how the query was read, each with a `code` and a `message`, such as `hybrid_search_active` or `boolean_operators_not_parsed_in_semantic_mode` |
| `keywordExpression` | keyword mode: the parsed expression. `TP53 AND apoptosis NOT mouse -zebrafish` reads as `{title abstract} : ((("TP53" AND "apoptosis") NOT "mouse" NOT "zebrafish"))` |
| `corpusSize` | papers in the collection |
| `yearNote` | what the years mean |
| `tookMs` | time taken |

Each result has `doi`, `pmid`, `title`, `authors`, `year`, `yearType` (`first published`),
`journal`, `abstract`, `citations`, `isOpenAccess`, `oaStatus`, `type`, `language`, `studyTypes`
(left out when the paper has none) and the scores: `similarity` (semantic: cosine similarity of
the question and the abstract), `textRelevance` (keyword: the word-match score), `relevance` (the
ranking score scaled to 0 to 1), `signals` (the parts of the ranking) and, in hybrid search,
`exactTerms` (the required terms the paper contains). Titles, abstracts and journal names are
plain text.

## POST /papers

| Field | Type | Notes |
|---|---|---|
| `ids` | array of strings | required, 1 to 50: PubMed IDs (`21376230`, `PMID: 21376230`, a PubMed link) or DOIs in any case, with or without `https://doi.org/` or `doi:` |
| `format` | string | `json` (default), `ris` or `bibtex` |

The answer has `requested` (how many identifiers were sent), `count` (papers found), `results`
(each paper found, in the order asked, with `requested` and `matchedBy` added), `notFound` (valid
identifiers that are not in RBAi Scholar) and `unrecognized` (entries that are neither a PubMed ID
nor a DOI). RBAi Scholar holds biomedical journal abstracts, not every publication, so a
`notFound` identifier may still be a real paper.

## POST /similar

| Field | Type | Notes |
|---|---|---|
| `id` | string | required: one PubMed ID or DOI |
| `topK`, `offset`, `format` | | as for `/search` |
| filters | | as for `/search`, except `doi` and `pmid` |

The answer has `seed` (the paper named), `results` and `ranking`, which describes the order:
similarity to the seed paper's stored embedding, plus small citation and recency terms, with the
seed itself left out. A paper that is not in RBAi Scholar answers 404 `paper_not_found`, and one
without a stored embedding answers 422 `paper_not_searchable`.

## POST /references and POST /citing

| Field | Type | Notes |
|---|---|---|
| `id` | string | required: one PubMed ID or DOI |
| `topK` | integer | default 20, at most 100 |
| `offset` | integer | the next page, and `offset` + `topK` is at most 500 |
| `format` | string | `json` (default), `ris` or `bibtex` |

`/references` lists the papers in RBAi Scholar that the paper cites, and `/citing` the papers in
RBAi Scholar that cite it. The links come from OpenAlex. The answer has:

| Field | Meaning |
|---|---|
| `paper` | the paper named |
| `total` | `/references`: the works it cites, as OpenAlex lists them; `/citing`: its citation count |
| `inCorpus` | how many of those are papers in RBAi Scholar |
| `listed` | how many can be paged through, because a paper keeps its 500 most cited |
| `order` | the order, in words: most similar to the paper first, then papers without a stored embedding, most cited first |
| `results` | each paper with its `rank` and `similarity` |

A paper that is not in RBAi Scholar answers 404 `paper_not_found`. When the list is not
available, the answer is 422 `no_citation_data`, never an empty list.

## Citation files

With `format` set to `ris` (`application/x-research-info-systems`) or `bibtex`
(`application/x-bibtex`), the answer is a citation file instead of JSON, with a file name in
`Content-Disposition`. `X-RBAi-Count` gives the number of papers in it. For `/papers`, the headers
are `X-RBAi-Found` and `X-RBAi-Not-Found` instead. RIS imports into Zotero, Mendeley and EndNote,
and BibTeX into Zotero, Mendeley, JabRef and LaTeX.

## Errors

Every error is JSON with `error` (a sentence) and usually `code`.

| HTTP | `code` | Meaning |
|---|---|---|
| 400 | none, or a specific code | malformed request: for example a missing `query`, an unknown `mode`, `format` or `studyType`, more than 50 `ids`, `yearFrom` after `yearTo`, or a page limit passed. The `error` text says which |
| 401 | `missing_api_key` | no key, on a route that needs one |
| 403 | `invalid_api_key` | an unknown or revoked key, or a new one, because a new key starts working within about two minutes |
| 404 | `paper_not_found` | the paper is not in RBAi Scholar |
| 422 | `paper_not_searchable`, `no_citation_data` | the paper is in RBAi Scholar without the embedding or citation links the route needs |
| 429 | `quota_exceeded` | the day's searches are used up, and `Retry-After` gives the seconds until 00:00 UTC |
| 429 | `rate_limited` | too many requests in a short time, so wait a moment |
| 503 | `busy`, `index_unavailable` | briefly unavailable, so retry after `Retry-After` |
| 502 | `worker_error` | an unexpected failure, so retry after a few seconds |
