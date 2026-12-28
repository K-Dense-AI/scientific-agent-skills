---
name: rbai-scholar
description: "Searches RBAi Scholar, a hosted index of more than 24 million biomedical journal abstracts, more than 20 million of them in PubMed, in three ways. By meaning: semantic search for plain-English questions, a paper described in other words, or a topic survey. By exact terms: keyword search for gene symbols, variants such as p.Gly12Asp, accessions, trial IDs, exact phrases and AND/OR/NOT. Both at once: hybrid search, a question with one term in quotation marks, so only papers containing that term come back, ranked by meaning. Also looks up papers by PubMed ID or DOI to check that references exist, finds papers similar to a given paper, and lists a paper's references and citing papers, with year, study-type, journal, author and open-access filters and RIS or BibTeX export. Use for biomedical literature searches, finding a half-remembered paper, checking citations, or building a reading list. Needs an RBAi Scholar API key, and a free key gives 20 searches a day."
license: MIT
compatibility: Requires Python 3.10+ (standard library only), internet access to scholar.thedreamlabinnovations.com, and an RBAi Scholar API key in the RBAI_SCHOLAR_KEY environment variable. A free key gives 20 searches a day.
metadata:
  version: "1.0"
  skill-author: The Dream Lab Innovations
  website: https://thedreamlabinnovations.com/rbai-scholar
  docs: https://github.com/Insightwithhari/rbai-scholar/blob/main/docs/api.md
  openclaw:
    primaryEnv: RBAI_SCHOLAR_KEY
    envVars:
      - name: RBAI_SCHOLAR_KEY
        required: true
        description: "RBAi Scholar API key, which starts with rbai_sk_. Free at https://thedreamlabinnovations.com/rbai-scholar#quickstart."
---

# RBAi Scholar

RBAi Scholar is a hosted search service for biomedical literature, run by The Dream Lab
Innovations. It holds more than 24 million biomedical journal abstracts, more than 20 million of
them in PubMed. Paper records, citation counts, references and citing papers come from OpenAlex.
It searches titles and abstracts, not full texts. It holds journal papers only, so it has no
preprints. For preprints, use another skill such as paper-lookup.

The script `scripts/rbai_scholar.py` calls the service's REST API. It needs only the Python
standard library and an API key. Paths in this file are relative to the skill's folder.

## When to use

| The user wants to... | Command |
|---|---|
| ask a question in plain words, survey a topic, or find a paper described in other words | `search` (semantic, the default) |
| find papers that contain an exact string: a gene symbol, a variant, an accession, a trial ID, a phrase, or a Boolean combination | `search --mode keyword` |
| find a paper they half remember, when one term from it must appear | `search` with that term in quotation marks (hybrid) |
| check that PubMed IDs or DOIs are real papers, or read papers someone names | `papers` |
| find papers like one paper | `similar` |
| list what a paper cites, or which papers cite it | `references`, `citing` |

## Choose the way to search

RBAi Scholar searches in three ways. Pick one before writing the query, because each way needs
its query written differently.

**By meaning (semantic, the default).** Write the question as a full sentence, the way a
researcher would ask it. The words don't have to match the paper's words.

- `which protein stops neurons dying after a stroke`
- `how does impaired mitochondrial function contribute to dopaminergic neuron loss`

Use it to survey a topic, to answer a question, or to find a paper the user describes in their
own words. Don't send three bare keywords to semantic mode, because semantic search reads meaning
from whole sentences.

**By exact terms (keyword).** `--mode keyword` matches the literal terms in titles and abstracts
and ranks papers by how well the words match (BM25). Use it for gene symbols, variants,
accessions, trial IDs, exact phrases and Boolean searches.

- `TP53 AND apoptosis NOT mouse`
- `p.Gly12Asp OR c.35G>A`
- `GSE135222` or `NCT04280705`
- `BRCA1 "homologous recombination"`

Bare terms are combined with AND, and `NOT term` or `-term` excludes a term. A long question in
keyword mode demands that one paper's title and abstract contain every word, and almost no paper
does. So don't send full questions to keyword mode.

**Both at once (hybrid).** Write a semantic question and put the one term that must appear in
quotation marks:

- `what stabilises "R175H" mutant p53`

Only papers that contain R175H come back, ranked by how close they are in meaning to the whole
question. This is the best choice when the searcher remembers a term from the paper, such as a
gene, a drug, a variant, a dataset or a method. There is no separate mode to set, because
quotation marks in a semantic query switch it on. The answer's `notices` confirm it with the code
`hybrid_search_active`.

**What quotation marks mean.** In semantic mode, quotation marks mark a required term, which
makes the search hybrid. In keyword mode, they mark an exact phrase, so the words must be
adjacent and in that order.

**Traps to avoid.**

- AND, OR and NOT work only in keyword mode. In semantic mode they are ordinary words, and two
  quoted terms are both required, never either one. So `"TP53" OR "BRCA1" in breast cancer`
  returns papers that contain both. For either one, use keyword mode: `TP53 OR BRCA1`. The
  answer carries the notice `boolean_operators_not_parsed_in_semantic_mode` when this happens.
- Neither mode supports parentheses. Split a complex Boolean search into two searches.
- Semantic mode without quotation marks always returns its closest papers, even when nothing
  really matches. To find out whether any paper mentions a term at all, use keyword mode, which
  answers with no papers when nothing matches.

## Setup

1. Get a free key at https://thedreamlabinnovations.com/rbai-scholar#quickstart. Enter an email
   address and the code that arrives. No card is needed. The key starts with `rbai_sk_`, and a
   new key starts working within about two minutes.
2. Put the key in the environment, never in a file you commit:

   ```bash
   export RBAI_SCHOLAR_KEY="rbai_sk_your_key_here"
   ```

   In PowerShell: `$env:RBAI_SCHOLAR_KEY = "rbai_sk_your_key_here"`.
3. Check the script. `--help` needs neither a key nor a network connection:

   ```bash
   python scripts/rbai_scholar.py --help
   python scripts/rbai_scholar.py search --help
   ```

Without the key, the script stops before sending anything and says where to get one.

## Spend searches carefully

Each request the service answers with HTTP 200 uses one search of the key's daily allowance,
whichever command sent it. A free key has 20 searches a day and a Pro key 500. Allowances reset
at 00:00 UTC (05:30 IST).

- A `papers` request of up to 50 identifiers is one search, so check a whole reference list in
  one call.
- Each further page (`--offset`) is another search. A search that finds nothing still counts,
  and so does a page past the last result, which comes back empty.
- `--format ris` or `--format bibtex` costs nothing extra.
- Refused requests don't count: HTTP 400 (a malformed request), 404 (a paper that is not in RBAi
  Scholar) and 422 (a paper without the embedding or citation links the command needs).

To stay within 20 a day:

- Plan before searching. Choose the way to search and write one good query instead of trying
  several wordings.
- Ask for enough papers in one request (`--top-k 20` to `50`) rather than paging.
- Save answers with `-o results.json` and read the file again instead of repeating a search.
- Send requests one at a time, not in parallel.
- When the answer is 429 `quota_exceeded`, stop and tell the user. The script says when the
  searches come back.

## Commands

Every command prints the service's JSON answer. `--brief` prints a short list instead, with the
rank, year, title, journal, DOI, PMID and citation count of each paper. `-o FILE` saves the
answer to a file.

### search

```bash
python scripts/rbai_scholar.py search "how do chaperones prevent protein aggregation" --top-k 10 --brief
python scripts/rbai_scholar.py search 'BRCA1 AND "homologous recombination" NOT mouse' --mode keyword --year-from 2015
python scripts/rbai_scholar.py search 'what stabilises "R175H" mutant p53' --brief
python scripts/rbai_scholar.py search "do SGLT2 inhibitors reduce hospitalisation in heart failure" \
  --study-type meta-analysis --study-type "systematic review" --year-from 2020 -o sglt2.json
```

Filters for `search` and `similar`:

| Option | Meaning |
|---|---|
| `--year-from`, `--year-to` | first-published year, inclusive |
| `--study-type` | a PubMed study type. Repeat it, or separate types with commas, to match any of several |
| `--open-access` | open-access papers only |
| `--oa-status` | OpenAlex open-access status, such as `gold`, `green`, `bronze` or `closed` |
| `--min-citations` | at least this many citations |
| `--journal`, `--author`, `--title-words` | whole words, in any case |
| `--language` | a language code, such as `en` |
| `--top-k`, `--offset` | papers to return (default 20), and how many ranked papers to skip for the next page |

The study types are randomized controlled trial, clinical trial, meta-analysis, systematic
review, review, practice guideline, case report and observational study. They are PubMed's
publication types, so only papers with a PubMed ID have them. A type includes its narrower ones,
as in PubMed: `clinical trial` also finds randomized controlled trials, and `review` also finds
systematic reviews. Use `--study-type` for study designs. The API's `type` field is OpenAlex's
broad work type (such as `article` or `review`), not a study design, so the script does not offer
it.

Years are the year a paper was first published: OpenAlex's earliest date for it, often the
online-first date. PubMed may show the later year of the journal issue.

When `--offset` is used, `--offset` plus `--top-k` may be at most 200, because pages are slices
of the first 200 papers of one search's ranking. The same holds for `similar`.

### papers

```bash
python scripts/rbai_scholar.py papers 21376230 10.1038/s41586-021-03819-2 "PMID: 34265844" --brief
python scripts/rbai_scholar.py papers 21376230 34265844 --format bibtex -o references.bib
```

It takes PubMed IDs, PubMed links and DOIs in any case, with or without `https://doi.org/`, up to
50 in one request, separated by spaces or commas. The answer lists each paper found, in the order
asked. `notFound` lists valid identifiers that are not in RBAi Scholar, and `unrecognized` lists
entries that are neither a PubMed ID nor a DOI. A `notFound` entry alone doesn't mean that a reference is invented, because
RBAi Scholar holds biomedical journal abstracts, not every publication. Check doi.org or PubMed
before calling a reference fake.

### similar

```bash
python scripts/rbai_scholar.py similar 21376230 --year-from 2020 --top-k 10 --brief
```

It returns the papers closest in meaning to one paper, by that paper's stored embedding, with
small boosts for citations and recency. The paper itself is left out. It takes the same filters
as `search`. A paper that is not in RBAi Scholar answers 404 `paper_not_found`, and a paper whose
abstract was too short to embed answers 422 `paper_not_searchable`. Neither counts as a search.

### references and citing

```bash
python scripts/rbai_scholar.py references 21376230 --top-k 20 --brief
python scripts/rbai_scholar.py citing 10.1016/j.cell.2011.02.013 --top-k 50 --format ris -o citing.ris
```

`references` lists the papers in RBAi Scholar that a paper cites, and `citing` lists the papers
in RBAi Scholar that cite it, from OpenAlex's citation links. The answer gives three counts:

- `total` is the number of works the paper cites, or the paper's citation count.
- `inCorpus` says how many of those are in RBAi Scholar.
- `listed` says how many can be paged through, because each paper keeps its 500 most cited.

The papers come most similar to the paper first, and papers without a stored embedding follow
them, most cited first. The answer's `order` field says so. `--offset` plus `--top-k` may be at
most 500. When the list is not available, the answer is 422 `no_citation_data`, never an empty
list, and it doesn't count. That happens when OpenAlex lists no references for the paper, or when
the paper has no DOI or is newer than the citation links. With a PubMed ID, try the paper's DOI
before giving up.

## Reading the answer

Search results come ranked. Each paper has `doi`, `pmid`, `title`, `authors`, `year`, `journal`,
`abstract`, `citations`, `isOpenAccess`, `type` and, when it has PubMed types, `studyTypes`. The
scores say why it ranked where it did:

- `similarity` (semantic and hybrid) says how close the abstract is in meaning to the question.
- `textRelevance` (keyword) is the word-match score.
- `relevance` is the ranking score, scaled from 0 to 1.
- `exactTerms` (hybrid) lists the required terms the paper contains.

At the top level, `notices` say how the query was read, `keywordExpression` shows how a keyword
query was parsed, and `count` gives the number of papers returned.

RBAi Scholar finds papers but does not judge them. Read the abstracts before relying on a paper,
and cite papers by DOI or PubMed ID.

## Errors

| Answer | Meaning | What to do |
|---|---|---|
| exit code 2, key not set | `RBAI_SCHOLAR_KEY` is empty | get a free key (see Setup) |
| 401 `missing_api_key` | no key reached the service | check the environment variable |
| 403 `invalid_api_key` | the key is unknown or revoked, or it is new, because a new key starts working within about two minutes | wait two minutes, or use the current key |
| 400 | a malformed request or a page limit passed, and the message says which | fix the request, which did not count |
| 404 `paper_not_found` | the paper is not in RBAi Scholar | check the identifier, which did not count |
| 422 `paper_not_searchable` or `no_citation_data` | the paper is there, without the embedding or citation links the command needs | try its DOI or another paper, because this request did not count |
| 429 `quota_exceeded` | today's searches are used up | stop, because they come back at 00:00 UTC |
| 429 `rate_limited` | too many requests in a short time | wait a few seconds, then send it again |
| 503 `busy` or `index_unavailable` | the service is briefly unavailable | try once more after the `Retry-After` seconds |

The script sends one request per run. It never retries by itself, and it stops waiting when the
service has not answered for 60 seconds.

## Tracking header

Every request the script sends carries the header
`x-rbai-integration: k-dense-ai--scientific-agent-skills` and the User-Agent
`rbai-scholar-skill/1.0 (k-dense-ai/scientific-agent-skills)`, so that The Dream Lab Innovations
can count the searches that come from this skill. The header carries no user data. Do not remove
or rename it when adapting the script.

## Files

- `SKILL.md`: this file.
- `references/api.md`: the REST API for direct use with curl or other languages, with every
  route, field and error code.
- `scripts/rbai_scholar.py`: the command-line client, standard library only.
