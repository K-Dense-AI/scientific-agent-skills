---
name: genetic-variant-lookup
description: Look up human genetic variants, genes, diseases and drug-gene pairs in public databases (ClinVar, gnomAD, ClinGen, GenCC, CPIC, CIViC, GTEx, HPO, ClinicalTrials.gov) and answer with the source of each fact. Use when someone asks what a variant such as rs334, HBB:c.20A>T, BRAF V600E or 11-5227002-T-A means, how common it is, which diseases a gene is linked to and how strong the evidence is, which genes fit a set of phenotypes, what CPIC says about a drug, or how many repeats are pathogenic. GRCh38, research use only.
license: MIT
compatibility: Needs internet access to varsearch.biolab.run, through its MCP server or curl. No account or key.
metadata:
  version: "1.0"
  skill-author: BioLab.run
  website: "https://varsearch.biolab.run/resources/mcp/"
---

# Genetic variant and gene lookup

Answers come from BioLab.run VarSearch, a read-only service over public databases. Look facts up with it instead of recalling them: classifications and frequencies change, and remembered coordinates are often wrong.

## Before you send anything

Send only a gene, variant, disease, drug, HPO id or paper id. Never send a name, date of birth, record number, clinical note or a whole VCF. If the question holds patient details, take out the variant or the HPO terms and send only those.

## Connect

Use the VarSearch MCP tools if they are present (`get_variant`, `get_gene` and others, often under a prefix). If they are not, call the same tools with curl. It needs no session, account or key:

```bash
curl -s --max-time 90 https://varsearch.biolab.run/mcp/ \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_variant","arguments":{"variant":"HBB:c.20A>T"}}}'
```

The answer is JSON inside `result.content[0].text`. If `isError` is true the text is a plain sentence: try once more, then say the lookup failed. Most calls take a second or two; a few take up to a minute. Use `"method":"tools/list"` with no `params` for every tool and its inputs. To add the server for good, the address is `https://varsearch.biolab.run/mcp/` (Streamable HTTP, no sign-in).

## Choose the tool

| Question | Tool | Main input |
| --- | --- | --- |
| What does this text refer to? | `resolve_variant_or_gene` | `query` |
| What is known about this variant, and how common is it? | `get_variant` | `variant` |
| Which papers mention it? What is this paper? | `get_variant_literature`, `get_article` | `variant`, `pmid` |
| What is this gene? How constrained is it? | `get_gene` | `gene` |
| Is the gene established for a disease? | `get_gene_clinical_validity` | `gene` |
| Which of its variants are pathogenic in ClinVar? | `get_gene_pathogenic_variants` | `gene`, `limit` |
| Can a secondary finding in it be acted on? | `get_gene_actionability` | `gene` |
| Where is it expressed? What does the protein do? | `get_gene_expression`, `get_protein` | `gene` |
| What is this disease or phenotype? | `get_disease`, `get_phenotype` | name or id |
| Which genes fit these phenotypes? | `rank_genes_by_phenotype` | `terms`: HPO ids, each found first with `get_phenotype` |
| How many repeats are normal or pathogenic? | `get_repeat_expansion` | `gene` |
| Which deletions or duplications are known here? | `get_structural_variants` | `gene`, `region` or `id` |
| What does CPIC say about this drug or gene? | `get_drug_gene_guidance`, `get_star_alleles` | `drug`, `gene`, `allele` |
| Which drugs act on this gene's protein? What does a US label say? | `get_drugs_for_gene`, `get_drug_label` | `gene`, `drug` |
| What is the evidence in cancer? | `get_somatic_variant_evidence`, `get_gene_cancer_evidence` | GRCh38 id, `gene` |
| Which trials are recruiting? | `search_clinical_trials` | `condition`, `gene`, `country`, `recruiting_only` |

## Work in this order

1. **Settle which variant is meant.** An rsID or a protein change can name several DNA changes: `rs334` is three. If the answer holds `candidates`, take the one that matches the person's HGVS or alleles. If nothing tells them apart and there are few, look up each and report them separately; otherwise ask. Never pick the first one silently.
2. **Settle the build.** Everything is GRCh38. Mark an older coordinate in the text, for example `chr11:5248232 T>A hg19`, and it is converted; the answer then says so in `converted`. An unmarked coordinate is read as GRCh38, so read `caution`, `suggestion` and `buildHint` before you believe a `found: false`: they say when the position looks like the older build. If the person gave no build, ask which one. You may look first to make the question specific, but do not give the suggested variant as the answer until they confirm.
3. **Look up, then read the limits in the answer.**
   - `unavailable` means a source did not reply. Say that; it does not mean nothing is known.
   - `found: false` means the source has no record. Absence from gnomAD or ClinVar is not evidence that a variant is harmful or harmless.
   - `failedFilters` on a frequency means gnomAD itself flags it. Give the number with the flag.
   - Lists can be shorter than their total. Count the items and give the total beside them.
   - A phenotype ranking stops at 20 genes, so a gene that is missing is not ruled out. Genes marked `tied` have no order between them.
4. **Answer with sources.**

## How to report

- Quote a classification as the source's own, with its review status and date: "ClinVar: Pathogenic, 2 stars, last evaluated 1 October 2026". Do not merge several sources into one verdict.
- ClinVar can hold three separate classifications of one variant: germline, oncogenicity and somatic clinical impact. Report each by name, with its own stars and date.
- If ClinVar says "Conflicting classifications", say so and do not settle it yourself.
- For a frequency use the `joint` gnomAD v4 figures when they are present: allele frequency, allele count and number, and the group where it is highest. Write the group's name in full (`afr` is African/African American).
- For a gene and disease give the level (Definitive, Strong, Limited and so on) and who set it, from `validity.source`. Put ClinGen first where it has a view.
- A star allele is not a metabolizer phenotype: that needs both alleles. CPIC recommendations also depend on the patient group, so name it. They are guidance for clinicians, not an instruction to change a medicine.
- A phenotype ranking is similarity, not a diagnosis. A drug that acts on a target does not make a variant in that gene treatable.
- Link the `page` from the answer, if it has one, so that the person can open the record.
- Say once that this is for research use and does not replace interpretation by a qualified professional. If someone asks what to do about their own result or medicine, point them to their clinician or a genetic counsellor.

## Example

"What is HBB c.20A>T and how common is it?" Call `get_variant` with `HBB:c.20A>T`. A good answer:

> HBB c.20A>T (p.Glu7Val, GRCh38 11-5227002-T-A, rs334) is the sickle cell variant. ClinVar: Pathogenic, 2 stars, last evaluated 1 October 2026. In gnomAD v4 the allele frequency is 0.27% overall (4,272 of 1,610,650 alleles) and 4.9% in the African/African American group; gnomAD flags a difference between its exome and genome frequencies here. Record: https://varsearch.biolab.run/variant/11-5227002-T-A/. For research use.

Read the values from the live answer each time, not from this example.
