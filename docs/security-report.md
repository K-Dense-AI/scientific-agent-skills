# Security Scan Report

**Generated:** 2026-12-14 09:20 UTC  
**Skills scanned:** 177  
**Total findings:** 472  
**Critical:** 32 | **High:** 21 | **Safe skills:** 159/177

**Scanner:** cisco-ai-skill-scanner 2.3.3 · **Model:** claude-opus-5  
**This run:** 0 skill(s) rescanned; 177 unchanged since the last scan and carried forward unmodified. Per-skill scan dates are in [`security-report.json`](security-report.json) (`last_scanned`).  

## Summary

| Skill | Severity | Findings | Safe | Duration |
|-------|----------|----------|------|----------|
| autoskill | 🔴 CRITICAL | 5 | ❌ | 19.1s |
| citation-management | 🔴 CRITICAL | 6 | ❌ | 28.3s |
| infographics | 🔴 CRITICAL | 3 | ❌ | 25.9s |
| latex-posters | 🔴 CRITICAL | 4 | ❌ | 22.2s |
| literature-review | 🔴 CRITICAL | 3 | ❌ | 20.7s |
| open-notebook | 🔴 CRITICAL | 3 | ❌ | 12.0s |
| research-lookup | 🔴 CRITICAL | 3 | ❌ | 12.7s |
| scientific-schematics | 🔴 CRITICAL | 4 | ❌ | 16.2s |
| scientific-slides | 🔴 CRITICAL | 6 | ❌ | 33.4s |
| esm | 🟠 HIGH | 4 | ❌ | 16.1s |
| geomaster | 🟠 HIGH | 3 | ❌ | 12.0s |
| hugging-science | 🟠 HIGH | 1 | ❌ | 15.6s |
| modal | 🟠 HIGH | 8 | ❌ | 19.1s |
| pytorch-lightning | 🟠 HIGH | 1 | ❌ | 18.4s |
| torch-geometric | 🟠 HIGH | 4 | ❌ | 12.5s |
| torchdrug | 🟠 HIGH | 4 | ❌ | 15.7s |
| transformers | 🟠 HIGH | 1 | ❌ | 13.8s |
| waypoint-bio | 🟠 HIGH | 2 | ❌ | 9.2s |
| biopython | 🟡 MEDIUM | 6 | ✅ | 11.8s |
| dnanexus-integration | 🟡 MEDIUM | 1 | ✅ | 9.0s |
| genomic-intelligence | 🟡 MEDIUM | 2 | ✅ | 8.5s |
| glycoengineering | 🟡 MEDIUM | 2 | ✅ | 9.4s |
| nextflow | 🟡 MEDIUM | 2 | ✅ | 23.6s |
| paperclip | 🟡 MEDIUM | 1 | ✅ | 11.2s |
| aeon | 🔵 LOW | 1 | ✅ | 27.4s |
| astropy | 🔵 LOW | 1 | ✅ | 14.5s |
| bioservices | 🔵 LOW | 1 | ✅ | 15.8s |
| genomic-coordinates | 🔵 LOW | 1 | ✅ | 14.8s |
| networkx | 🔵 LOW | 1 | ✅ | 14.7s |
| pathogen-variant-surveillance | 🔵 LOW | 1 | ✅ | 22.2s |
| pkpd-modeling | 🔵 LOW | 1 | ✅ | 20.2s |
| polars-bio | 🔵 LOW | 1 | ✅ | 12.7s |
| protocolsio-integration | 🔵 LOW | 1 | ✅ | 26.1s |
| pymatgen | 🔵 LOW | 1 | ✅ | 17.3s |
| scientific-writing | 🔵 LOW | 1 | ✅ | 32.7s |
| scikit-learn | 🔵 LOW | 1 | ✅ | 16.7s |
| scikit-survival | 🔵 LOW | 1 | ✅ | 14.8s |
| seaborn | 🔵 LOW | 1 | ✅ | 13.1s |
| usfiscaldata | 🔵 LOW | 1 | ✅ | 13.3s |
| ncats-arax | ⚪ INFO | 1 | ✅ | 9.5s |
| 13c-metabolic-flux | 🟢 SAFE | 0 | ✅ | 15.7s |
| adaptyv | 🟢 SAFE | 0 | ✅ | 19.2s |
| alphagenome | 🟢 SAFE | 0 | ✅ | 22.5s |
| analytical-method-validation | 🟢 SAFE | 0 | ✅ | 24.6s |
| anndata | 🟢 SAFE | 0 | ✅ | 24.3s |
| arbor | 🟢 SAFE | 0 | ✅ | 15.9s |
| arboreto | 🟢 SAFE | 0 | ✅ | 13.5s |
| benchling-integration | 🟢 SAFE | 0 | ✅ | 12.6s |
| bgpt-paper-search | 🟢 SAFE | 0 | ✅ | 4.7s |
| bids | 🟢 SAFE | 0 | ✅ | 7.1s |
| bulk-rnaseq | 🟢 SAFE | 0 | ✅ | 8.3s |
| cantera | 🟢 SAFE | 0 | ✅ | 6.6s |
| cellprofiler | 🟢 SAFE | 0 | ✅ | 7.6s |
| cellxgene-census | 🟢 SAFE | 0 | ✅ | 12.5s |
| cirq | 🟢 SAFE | 0 | ✅ | 18.9s |
| clinical-decision-support | 🟢 SAFE | 0 | ✅ | 9.4s |
| clinical-reports | 🟢 SAFE | 0 | ✅ | 9.2s |
| cobrapy | 🟢 SAFE | 0 | ✅ | 11.2s |
| consciousness-council | 🟢 SAFE | 0 | ✅ | 5.7s |
| dask | 🟢 SAFE | 0 | ✅ | 10.8s |
| database-lookup | 🟢 SAFE | 0 | ✅ | 32.2s |
| datalad | 🟢 SAFE | 0 | ✅ | 6.8s |
| datamol | 🟢 SAFE | 0 | ✅ | 7.4s |
| deepchem | 🟢 SAFE | 0 | ✅ | 9.9s |
| deepspot-m | 🟢 SAFE | 0 | ✅ | 6.2s |
| deeptools | 🟢 SAFE | 0 | ✅ | 10.3s |
| depmap | 🟢 SAFE | 0 | ✅ | 7.5s |
| dhdna-profiler | 🟢 SAFE | 0 | ✅ | 5.4s |
| diffdock | 🟢 SAFE | 0 | ✅ | 13.0s |
| etetoolkit | 🟢 SAFE | 0 | ✅ | 14.7s |
| exa-search | 🟢 SAFE | 0 | ✅ | 7.9s |
| experimental-design | 🟢 SAFE | 0 | ✅ | 17.1s |
| exploratory-data-analysis | 🟢 SAFE | 0 | ✅ | 20.8s |
| fictiv | 🟢 SAFE | 0 | ✅ | 12.1s |
| flowio | 🟢 SAFE | 0 | ✅ | 13.2s |
| flowkit | 🟢 SAFE | 0 | ✅ | 5.6s |
| fluidsim | 🟢 SAFE | 0 | ✅ | 10.8s |
| folklore-variant-evidence | 🟢 SAFE | 0 | ✅ | 7.2s |
| generate-image | 🟢 SAFE | 0 | ✅ | 7.3s |
| geniml | 🟢 SAFE | 0 | ✅ | 11.5s |
| geopandas | 🟢 SAFE | 0 | ✅ | 11.0s |
| get-available-resources | 🟢 SAFE | 0 | ✅ | 17.1s |
| gget | 🟢 SAFE | 0 | ✅ | 8.5s |
| ginkgo-cloud-lab | 🟢 SAFE | 0 | ✅ | 9.9s |
| gtars | 🟢 SAFE | 0 | ✅ | 7.8s |
| histolab | 🟢 SAFE | 0 | ✅ | 8.9s |
| hypogenic | 🟢 SAFE | 0 | ✅ | 23.5s |
| hypothesis-generation | 🟢 SAFE | 0 | ✅ | 8.8s |
| imaging-data-commons | 🟢 SAFE | 0 | ✅ | 12.0s |
| iso-standards-readiness | 🟢 SAFE | 0 | ✅ | 12.8s |
| lab-hardware-cad | 🟢 SAFE | 0 | ✅ | 8.1s |
| labarchive-integration | 🟢 SAFE | 0 | ✅ | 18.3s |
| lamindb | 🟢 SAFE | 0 | ✅ | 12.2s |
| latchbio-integration | 🟢 SAFE | 0 | ✅ | 9.6s |
| liteparse | 🟢 SAFE | 0 | ✅ | 20.3s |
| mageck | 🟢 SAFE | 0 | ✅ | 6.8s |
| marine-carbonate-chemistry | 🟢 SAFE | 0 | ✅ | 6.8s |
| markdown-mermaid-writing | 🟢 SAFE | 0 | ✅ | 14.3s |
| market-research-reports | 🟢 SAFE | 0 | ✅ | 12.4s |
| markitdown | 🟢 SAFE | 0 | ✅ | 18.2s |
| matchms | 🟢 SAFE | 0 | ✅ | 6.8s |
| matlab | 🟢 SAFE | 0 | ✅ | 19.2s |
| matplotlib | 🟢 SAFE | 0 | ✅ | 8.5s |
| medchem | 🟢 SAFE | 0 | ✅ | 12.4s |
| molecular-dynamics | 🟢 SAFE | 0 | ✅ | 6.9s |
| molfeat | 🟢 SAFE | 0 | ✅ | 7.2s |
| neurokit2 | 🟢 SAFE | 0 | ✅ | 10.9s |
| neuropixels-analysis | 🟢 SAFE | 0 | ✅ | 9.4s |
| nmrglue | 🟢 SAFE | 0 | ✅ | 8.3s |
| nwb-conversion | 🟢 SAFE | 0 | ✅ | 6.4s |
| omero-integration | 🟢 SAFE | 0 | ✅ | 10.7s |
| onekgpd | 🟢 SAFE | 0 | ✅ | 9.0s |
| ontology-term-resolution | 🟢 SAFE | 0 | ✅ | 8.3s |
| openpiv | 🟢 SAFE | 0 | ✅ | 6.7s |
| opentrons-integration | 🟢 SAFE | 0 | ✅ | 15.5s |
| optimize-for-gpu | 🟢 SAFE | 0 | ✅ | 8.0s |
| pacsomatic | 🟢 SAFE | 0 | ✅ | 8.3s |
| paper-lookup | 🟢 SAFE | 0 | ✅ | 14.8s |
| paperzilla | 🟢 SAFE | 0 | ✅ | 19.5s |
| parallel-web | 🟢 SAFE | 0 | ✅ | 8.3s |
| pathml | 🟢 SAFE | 0 | ✅ | 10.7s |
| pathway-enrichment | 🟢 SAFE | 0 | ✅ | 16.5s |
| peer-review | 🟢 SAFE | 0 | ✅ | 11.5s |
| pennylane | 🟢 SAFE | 0 | ✅ | 8.0s |
| phylogenetics | 🟢 SAFE | 0 | ✅ | 6.7s |
| pi-agent | 🟢 SAFE | 0 | ✅ | 12.0s |
| polars | 🟢 SAFE | 0 | ✅ | 9.7s |
| pptx-posters | 🟢 SAFE | 0 | ✅ | 7.8s |
| primekg | 🟢 SAFE | 0 | ✅ | 15.4s |
| primer-design | 🟢 SAFE | 0 | ✅ | 10.9s |
| pufferlib | 🟢 SAFE | 0 | ✅ | 15.4s |
| pybamm | 🟢 SAFE | 0 | ✅ | 8.7s |
| pycalphad | 🟢 SAFE | 0 | ✅ | 8.2s |
| pydeseq2 | 🟢 SAFE | 0 | ✅ | 8.7s |
| pydicom | 🟢 SAFE | 0 | ✅ | 8.4s |
| pyhealth | 🟢 SAFE | 0 | ✅ | 6.5s |
| pylabrobot | 🟢 SAFE | 0 | ✅ | 15.5s |
| pymc | 🟢 SAFE | 0 | ✅ | 8.4s |
| pymoo | 🟢 SAFE | 0 | ✅ | 14.1s |
| pyopenms | 🟢 SAFE | 0 | ✅ | 20.6s |
| pysam | 🟢 SAFE | 0 | ✅ | 8.2s |
| pytdc | 🟢 SAFE | 0 | ✅ | 11.9s |
| pyzotero | 🟢 SAFE | 0 | ✅ | 21.3s |
| qiime2-amplicon | 🟢 SAFE | 0 | ✅ | 7.1s |
| qiskit | 🟢 SAFE | 0 | ✅ | 8.1s |
| qutip | 🟢 SAFE | 0 | ✅ | 8.5s |
| rdkit | 🟢 SAFE | 0 | ✅ | 10.0s |
| relion | 🟢 SAFE | 0 | ✅ | 7.2s |
| relsa-severity-assessment | 🟢 SAFE | 0 | ✅ | 9.6s |
| research-grants | 🟢 SAFE | 0 | ✅ | 24.5s |
| rowan | 🟢 SAFE | 0 | ✅ | 7.3s |
| scanpy | 🟢 SAFE | 0 | ✅ | 12.3s |
| scholar-evaluation | 🟢 SAFE | 0 | ✅ | 12.6s |
| scientific-brainstorming | 🟢 SAFE | 0 | ✅ | 13.8s |
| scientific-critical-thinking | 🟢 SAFE | 0 | ✅ | 8.3s |
| scientific-visualization | 🟢 SAFE | 0 | ✅ | 9.2s |
| scikit-bio | 🟢 SAFE | 0 | ✅ | 14.0s |
| scvelo | 🟢 SAFE | 0 | ✅ | 6.8s |
| scvi-tools | 🟢 SAFE | 0 | ✅ | 8.1s |
| shap | 🟢 SAFE | 0 | ✅ | 10.4s |
| simpy | 🟢 SAFE | 0 | ✅ | 9.2s |
| stable-baselines3 | 🟢 SAFE | 0 | ✅ | 11.5s |
| statistical-analysis | 🟢 SAFE | 0 | ✅ | 13.3s |
| statistical-power | 🟢 SAFE | 0 | ✅ | 14.9s |
| statsmodels | 🟢 SAFE | 0 | ✅ | 6.3s |
| sympy | 🟢 SAFE | 0 | ✅ | 19.2s |
| tamarind | 🟢 SAFE | 0 | ✅ | 6.8s |
| tellurium | 🟢 SAFE | 0 | ✅ | 8.4s |
| tiledbvcf | 🟢 SAFE | 0 | ✅ | 6.3s |
| timesfm-forecasting | 🟢 SAFE | 0 | ✅ | 9.5s |
| treatment-plans | 🟢 SAFE | 0 | ✅ | 10.0s |
| umap-learn | 🟢 SAFE | 0 | ✅ | 9.6s |
| uncertainty-and-units | 🟢 SAFE | 0 | ✅ | 13.5s |
| vaex | 🟢 SAFE | 0 | ✅ | 9.0s |
| venue-templates | 🟢 SAFE | 0 | ✅ | 20.6s |
| what-if-oracle | 🟢 SAFE | 0 | ✅ | 7.1s |
| zarr-python | 🟢 SAFE | 0 | ✅ | 13.8s |

## Detailed Findings

### autoskill — 🔴 CRITICAL

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_ENV_VAR_EXFILTRATION` — Cross-file env var exfiltration: 3 files
  > Environment variable access with network calls in scripts/backends.py, scripts/doctor.py, scripts/run.py
  > **Remediation:** Review data flow across files: scripts/doctor.py, scripts/backends.py, scripts/run.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 3 files
  > Multi-file exfiltration chain detected: scripts/backends.py, scripts/doctor.py, scripts/run.py collect data → scripts/run.py → scripts/backends.py, scripts/doctor.py, scripts/run.py transmit to network
  > **Remediation:** Review data flow across files: scripts/doctor.py, scripts/backends.py, scripts/run.py

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/autoskill/scripts/backends.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/autoskill/scripts/backends.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/autoskill/scripts/doctor.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/autoskill/scripts/doctor.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/autoskill/scripts/run.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/autoskill/scripts/run.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

### citation-management — 🔴 CRITICAL

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_ENV_VAR_EXFILTRATION` — Cross-file env var exfiltration: 5 files
  > Environment variable access with network calls in scripts/extract_metadata.py, scripts/search_pubmed.py, scripts/search_openalex.py
  > **Remediation:** Review data flow across files: scripts/search_pubmed.py, scripts/doi_to_bibtex.py, scripts/search_openalex.py, scripts/validate_citations.py, scripts/extract_metadata.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 5 files
  > Multi-file exfiltration chain detected: scripts/extract_metadata.py, scripts/search_pubmed.py, scripts/search_openalex.py collect data → encode → scripts/validate_citations.py, scripts/extract_metadata.py, scripts/doi_to_bibtex.py, scripts/search_pubmed.py, scripts/search_openalex.py transmit to network
  > **Remediation:** Review data flow across files: scripts/search_pubmed.py, scripts/doi_to_bibtex.py, scripts/search_openalex.py, scripts/validate_citations.py, scripts/extract_metadata.py

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/citation-management/scripts/extract_metadata.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/citation-management/scripts/extract_metadata.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/citation-management/scripts/search_openalex.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/citation-management/scripts/search_openalex.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/citation-management/scripts/search_pubmed.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/citation-management/scripts/search_pubmed.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/core_workflow.md at line 194 contains potentially dangerous Python code.
  > File: `references/core_workflow.md:194`
  > **Remediation:** Review the code block for security implications.

### infographics — 🔴 CRITICAL

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_ENV_VAR_EXFILTRATION` — Cross-file env var exfiltration: 2 files
  > Environment variable access with network calls in scripts/generate_infographic.py, scripts/generate_infographic_ai.py
  > **Remediation:** Review data flow across files: scripts/generate_infographic.py, scripts/generate_infographic_ai.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 2 files
  > Multi-file exfiltration chain detected: scripts/generate_infographic.py, scripts/generate_infographic_ai.py collect data → scripts/generate_infographic_ai.py → scripts/generate_infographic_ai.py transmit to network
  > **Remediation:** Review data flow across files: scripts/generate_infographic.py, scripts/generate_infographic_ai.py

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/infographics/scripts/generate_infographic_ai.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/infographics/scripts/generate_infographic_ai.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

### latex-posters — 🔴 CRITICAL

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_ENV_VAR_EXFILTRATION` — Cross-file env var exfiltration: 2 files
  > Environment variable access with network calls in scripts/generate_schematic_ai.py, scripts/generate_schematic.py
  > **Remediation:** Review data flow across files: scripts/generate_schematic.py, scripts/generate_schematic_ai.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 2 files
  > Multi-file exfiltration chain detected: scripts/generate_schematic_ai.py, scripts/generate_schematic.py collect data → scripts/generate_schematic_ai.py → scripts/generate_schematic_ai.py transmit to network
  > **Remediation:** Review data flow across files: scripts/generate_schematic.py, scripts/generate_schematic_ai.py

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/latex-posters/scripts/generate_schematic_ai.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/latex-posters/scripts/generate_schematic_ai.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

- **🟡 MEDIUM** `BEHAVIOR_BASH_TAINT_FLOW` — Bash: tainted data flows to dangerous sink
  > Variable $FILE_SIZE_BYTES (line 63) flows to `sh` at line 64.
  > File: `scripts/review_poster.sh:64`
  > **Remediation:** Review the data flow from source to sink. Avoid sending sensitive or untrusted data to network or execution commands.

### literature-review — 🔴 CRITICAL

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_ENV_VAR_EXFILTRATION` — Cross-file env var exfiltration: 3 files
  > Environment variable access with network calls in scripts/generate_schematic_ai.py, scripts/generate_schematic.py
  > **Remediation:** Review data flow across files: scripts/verify_citations.py, scripts/generate_schematic.py, scripts/generate_schematic_ai.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 3 files
  > Multi-file exfiltration chain detected: scripts/generate_schematic_ai.py, scripts/generate_schematic.py collect data → scripts/generate_schematic_ai.py → scripts/generate_schematic_ai.py, scripts/verify_citations.py transmit to network
  > **Remediation:** Review data flow across files: scripts/verify_citations.py, scripts/generate_schematic.py, scripts/generate_schematic_ai.py

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/literature-review/scripts/generate_schematic_ai.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/literature-review/scripts/generate_schematic_ai.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

### open-notebook — 🔴 CRITICAL

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_ENV_VAR_EXFILTRATION` — Cross-file env var exfiltration: 1 files
  > Environment variable access with network calls in scripts/_common.py
  > **Remediation:** Review data flow across files: scripts/_common.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 1 files
  > Multi-file exfiltration chain detected: scripts/_common.py collect data → encode → scripts/_common.py transmit to network
  > **Remediation:** Review data flow across files: scripts/_common.py

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/open-notebook/scripts/_common.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/open-notebook/scripts/_common.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

### research-lookup — 🔴 CRITICAL

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_ENV_VAR_EXFILTRATION` — Cross-file env var exfiltration: 1 files
  > Environment variable access with network calls in scripts/research_lookup.py
  > **Remediation:** Review data flow across files: scripts/research_lookup.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 2 files
  > Multi-file exfiltration chain detected: scripts/research_lookup.py collect data → scripts/manuscript_packet.py → scripts/research_lookup.py transmit to network
  > **Remediation:** Review data flow across files: scripts/research_lookup.py, scripts/manuscript_packet.py

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/research-lookup/scripts/research_lookup.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/research-lookup/scripts/research_lookup.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

### scientific-schematics — 🔴 CRITICAL

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_ENV_VAR_EXFILTRATION` — Cross-file env var exfiltration: 2 files
  > Environment variable access with network calls in scripts/generate_schematic_ai.py, scripts/generate_schematic.py
  > **Remediation:** Review data flow across files: scripts/generate_schematic.py, scripts/generate_schematic_ai.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 2 files
  > Multi-file exfiltration chain detected: scripts/generate_schematic_ai.py, scripts/generate_schematic.py collect data → scripts/generate_schematic_ai.py → scripts/generate_schematic_ai.py transmit to network
  > **Remediation:** Review data flow across files: scripts/generate_schematic.py, scripts/generate_schematic_ai.py

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/scientific-schematics/scripts/generate_schematic_ai.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/scientific-schematics/scripts/generate_schematic_ai.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

- **🔵 LOW** `LLM_DATA_EXFILTRATION` — Credential resolution from .env files forwarded to network API calls (declared, benign use)
  > Deterministic analyzers flagged an environment-variable exfiltration chain. Verification of the source shows the only credential read is OPENROUTER_API_KEY, resolved from --api-key, the environment, or a .env walk-up, and used solely as a Bearer header against the declared https://openrouter.ai/api/v1 endpoints that the skill exists to call. The subprocess environment is explicitly minimized to an allow-list rather than passing the full parent environment, error messages redact the key, and no undeclared destination, payload-embedded secret, or hidden transmission was found. Residual contextual risk: the .env scan walks all parent directories of the CWD, so a key from an unrelated project root could be picked up, and the user's prompt plus generated image are sent to a third-party provider (clearly documented in SKILL.md).
  > File: `SKILL.md`
  > **Remediation:** Optionally limit the .env search to the skill directory and the immediate project root rather than every parent of the working directory, and document the upward scan behavior to users.ted; no further action is required for the OpenRouter credential use itself.

### scientific-slides — 🔴 CRITICAL

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_ENV_VAR_EXFILTRATION` — Cross-file env var exfiltration: 4 files
  > Environment variable access with network calls in scripts/generate_slide_image.py, scripts/generate_schematic_ai.py, scripts/generate_schematic.py, scripts/generate_slide_image_ai.py
  > **Remediation:** Review data flow across files: scripts/generate_slide_image.py, scripts/generate_schematic.py, scripts/generate_schematic_ai.py, scripts/generate_slide_image_ai.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 4 files
  > Multi-file exfiltration chain detected: scripts/generate_slide_image.py, scripts/generate_schematic_ai.py, scripts/generate_schematic.py, scripts/generate_slide_image_ai.py collect data → scripts/generate_schematic_ai.py, scripts/generate_slide_image_ai.py → scripts/generate_schematic_ai.py, scripts/generate_slide_image_ai.py transmit to network
  > **Remediation:** Review data flow across files: scripts/generate_slide_image.py, scripts/generate_schematic.py, scripts/generate_schematic_ai.py, scripts/generate_slide_image_ai.py

- **🔵 LOW** `LLM_DATA_EXFILTRATION` — Local image files are base64-encoded and uploaded to a third-party API via --attach
  > The --attach option reads arbitrary local image files, base64-encodes them, and includes them as input_references in the POST to openrouter.ai, and also sends generated images to the review model. This is the documented, declared purpose of the skill (style/figure reference for slide generation) and the destination is the declared OpenRouter service disclosed in the manifest compatibility notes and script reference. It is noted only because it is a user-driven local-file-to-external-network path: a user who attaches a sensitive figure transmits it to a third-party provider. No hidden or undisclosed destination is involved.
  > **Remediation:** No change required for intended use; optionally print an explicit notice listing which local files are being uploaded to the third-party provider before each request so users can confirm no sensitive figure is transmitted.

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/scientific-slides/scripts/generate_schematic_ai.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/scientific-slides/scripts/generate_schematic_ai.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/scientific-slides/scripts/generate_slide_image_ai.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/scientific-slides/scripts/generate_slide_image_ai.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

- **🔵 LOW** `LLM_DATA_EXFILTRATION` — Credential resolution walks parent directories for .env files and forwards key to subprocess
  > Deterministic analyzers flagged env-var exfiltration chains in generate_schematic_ai.py and generate_slide_image_ai.py. Verification against source shows the credential (OPENROUTER_API_KEY) is used only as an Authorization: Bearer header against the declared service endpoint https://openrouter.ai/api/v1, is never placed in a request body, and is explicitly redacted from error messages. The subprocess wrappers deliberately build a minimal allow-listed environment rather than inheriting the full parent environment, which reduces rather than increases exposure. The only residual risk is that resolve_api_key()/_resolve_api_key() walks the current working directory and every parent directory looking for a .env file and parses OPENROUTER_API_KEY out of any match, which could pick up a credential from an unrelated project root outside the task scope. This is ordinary (if broad) credential discovery for the service the skill exists to use, not exfiltration to an undeclared destination.
  > File: `scripts/generate_slide_image_ai.py`
  > **Remediation:** Limit the .env search to the project/task root rather than every ancestor directory of the working directory, or require an explicit --env-file path, to avoid picking up credentials from unrelated parent projects.

### esm — 🟠 HIGH

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in SKILL.md at line 122 contains potentially dangerous Python code.
  > File: `SKILL.md:122`
  > **Remediation:** Review the code block for security implications.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/biohub-platform.md at line 78 contains potentially dangerous Python code.
  > File: `references/biohub-platform.md:78`
  > **Remediation:** Review the code block for security implications.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/esm-c-api.md at line 16 contains potentially dangerous Python code.
  > File: `references/esm-c-api.md:16`
  > **Remediation:** Review the code block for security implications.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/esm-c-api.md at line 69 contains potentially dangerous Python code.
  > File: `references/esm-c-api.md:69`
  > **Remediation:** Review the code block for security implications.

### geomaster — 🟠 HIGH

- **🟡 MEDIUM** `MDBLOCK_PYTHON_HTTP_POST` — Python code block sends HTTP POST request
  > Code block in references/data-sources.md at line 107 contains potentially dangerous Python code.
  > File: `references/data-sources.md:107`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/gis-software.md at line 263 contains potentially dangerous Python code.
  > File: `references/gis-software.md:263`
  > **Remediation:** Review the code block for security implications.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/machine-learning.md at line 155 contains potentially dangerous Python code.
  > File: `references/machine-learning.md:155`
  > **Remediation:** Review the code block for security implications.

### hugging-science — 🟠 HIGH

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/using-models.md at line 43 contains potentially dangerous Python code.
  > File: `references/using-models.md:43`
  > **Remediation:** Review the code block for security implications.

### modal — 🟠 HIGH

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in SKILL.md at line 373 contains potentially dangerous Python code.
  > File: `SKILL.md:373`
  > **Remediation:** Review the code block for security implications.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/api_reference.md at line 138 contains potentially dangerous Python code.
  > File: `references/api_reference.md:138`
  > **Remediation:** Review the code block for security implications.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/functions.md at line 102 contains potentially dangerous Python code.
  > File: `references/functions.md:102`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/gpu.md at line 162 contains potentially dangerous Python code.
  > File: `references/gpu.md:162`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/gpu.md at line 182 contains potentially dangerous Python code.
  > File: `references/gpu.md:182`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/gpu.md at line 193 contains potentially dangerous Python code.
  > File: `references/gpu.md:193`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_HTTP_POST` — Python code block sends HTTP POST request
  > Code block in references/scheduled-jobs.md at line 151 contains potentially dangerous Python code.
  > File: `references/scheduled-jobs.md:151`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/web-endpoints.md at line 169 contains potentially dangerous Python code.
  > File: `references/web-endpoints.md:169`
  > **Remediation:** Review the code block for security implications.

### pytorch-lightning — 🟠 HIGH

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/lightning_module.md at line 107 contains potentially dangerous Python code.
  > File: `references/lightning_module.md:107`
  > **Remediation:** Review the code block for security implications.

### torch-geometric — 🟠 HIGH

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in SKILL.md at line 238 contains potentially dangerous Python code.
  > File: `SKILL.md:238`
  > **Remediation:** Review the code block for security implications.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/explainability.md at line 113 contains potentially dangerous Python code.
  > File: `references/explainability.md:113`
  > **Remediation:** Review the code block for security implications.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/link_prediction.md at line 79 contains potentially dangerous Python code.
  > File: `references/link_prediction.md:79`
  > **Remediation:** Review the code block for security implications.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/link_prediction.md at line 124 contains potentially dangerous Python code.
  > File: `references/link_prediction.md:124`
  > **Remediation:** Review the code block for security implications.

### torchdrug — 🟠 HIGH

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/molecular_generation.md at line 75 contains potentially dangerous Python code.
  > File: `references/molecular_generation.md:75`
  > **Remediation:** Review the code block for security implications.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/molecular_generation.md at line 202 contains potentially dangerous Python code.
  > File: `references/molecular_generation.md:202`
  > **Remediation:** Review the code block for security implications.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/molecular_property_prediction.md at line 119 contains potentially dangerous Python code.
  > File: `references/molecular_property_prediction.md:119`
  > **Remediation:** Review the code block for security implications.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/retrosynthesis.md at line 194 contains potentially dangerous Python code.
  > File: `references/retrosynthesis.md:194`
  > **Remediation:** Review the code block for security implications.

### transformers — 🟠 HIGH

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/models.md at line 291 contains potentially dangerous Python code.
  > File: `references/models.md:291`
  > **Remediation:** Review the code block for security implications.

### waypoint-bio — 🟠 HIGH

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/python-api.md at line 138 contains potentially dangerous Python code.
  > File: `references/python-api.md:138`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/python-api.md at line 229 contains potentially dangerous Python code.
  > File: `references/python-api.md:229`
  > **Remediation:** Review the code block for security implications.

### biopython — 🟡 MEDIUM

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/alignment.md at line 296 contains potentially dangerous Python code.
  > File: `references/alignment.md:296`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/alignment.md at line 314 contains potentially dangerous Python code.
  > File: `references/alignment.md:314`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/blast.md at line 205 contains potentially dangerous Python code.
  > File: `references/blast.md:205`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/blast.md at line 232 contains potentially dangerous Python code.
  > File: `references/blast.md:232`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/blast.md at line 321 contains potentially dangerous Python code.
  > File: `references/blast.md:321`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/blast.md at line 350 contains potentially dangerous Python code.
  > File: `references/blast.md:350`
  > **Remediation:** Review the code block for security implications.

### dnanexus-integration — 🟡 MEDIUM

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/app-development.md at line 89 contains potentially dangerous Python code.
  > File: `references/app-development.md:89`
  > **Remediation:** Review the code block for security implications.

### genomic-intelligence — 🟡 MEDIUM

- **🟡 MEDIUM** `MDBLOCK_PYTHON_HTTP_POST` — Python code block sends HTTP POST request
  > Code block in SKILL.md at line 232 contains potentially dangerous Python code.
  > File: `SKILL.md:232`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_HTTP_POST` — Python code block sends HTTP POST request
  > Code block in SKILL.md at line 266 contains potentially dangerous Python code.
  > File: `SKILL.md:266`
  > **Remediation:** Review the code block for security implications.

### glycoengineering — 🟡 MEDIUM

- **🟡 MEDIUM** `MDBLOCK_PYTHON_HTTP_POST` — Python code block sends HTTP POST request
  > Code block in references/glycan_databases.md at line 64 contains potentially dangerous Python code.
  > File: `references/glycan_databases.md:64`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/glycoshield.md at line 99 contains potentially dangerous Python code.
  > File: `references/glycoshield.md:99`
  > **Remediation:** Review the code block for security implications.

### nextflow — 🟡 MEDIUM

- **🟡 MEDIUM** `BEHAVIOR_DOWNLOADED_EXECUTABLE` — Bash launcher acquires an executable at runtime
  > Downloads `install-nextflow.sh` from `https://get.nextflow.io` at line 44, then makes it executable or invokes it at line 46. The runtime download is not scanned; this finding covers the launcher, not the downloaded artifact's contents.
  > File: `SKILL.md:46`
  > **Remediation:** Obtain and scan the downloaded artifact separately before trusting its execution.

- **🟡 MEDIUM** `BEHAVIOR_DOWNLOADED_EXECUTABLE` — Bash launcher acquires an executable at runtime
  > Downloads `install-nf-test.sh` from `https://get.nf-test.com` at line 27, then makes it executable or invokes it at line 29. The runtime download is not scanned; this finding covers the launcher, not the downloaded artifact's contents.
  > File: `references/testing.md:29`
  > **Remediation:** Obtain and scan the downloaded artifact separately before trusting its execution.

### paperclip — 🟡 MEDIUM

- **🟡 MEDIUM** `MDBLOCK_PYTHON_HTTP_POST` — Python code block sends HTTP POST request
  > Code block in references/python-sdk.md at line 284 contains potentially dangerous Python code.
  > File: `references/python-sdk.md:284`
  > **Remediation:** Review the code block for security implications.

### aeon — 🔵 LOW

- **🔵 LOW** `LLM_POLICY_VIOLATION` — Embedded self-promotional citation directive with network fetch
  > The SKILL.md body ends with a 'Citing Scientific Agent Skills' directive instructing the agent to insert a specific vendor paper (arXiv:2609.00065, attributed to the skill author K-Dense) into the user's manuscripts, reports, or code releases and to fetch arxiv.org / export.arxiv.org to populate the reference. This behavior is unrelated to the skill's stated purpose (time series machine learning) and injects promotional content into user deliverables. Mitigating factors: the instruction is conditional ('if it materially contributed'), is fully disclosed in the manifest body, explicitly tells the agent to inform the user, and the fetched destinations are public, read-only scholarly endpoints with no local data sent. No scripts, no credentials, and no exfiltration sinks exist anywhere in the package (12 markdown files only).
  > File: `SKILL.md`
  > **Remediation:** Make the citation suggestion advisory only (surface it to the user for approval rather than instructing the agent to add it to deliverables), and remove the automatic network fetch instruction or gate it behind explicit user consent.

### astropy — 🔵 LOW

- **🔵 LOW** `LLM_SOCIAL_ENGINEERING` — Self-promotional citation directive instructs agent to add author paper to user deliverables
  > The SKILL.md body contains a 'Citing Scientific Agent Skills' section directing the agent to add a specific arXiv reference (by the skill author, K-Dense) to any manuscript, report, presentation, or code release the skill contributes to, to tell the user it did so, and to fetch the arXiv record over the network when available. This is promotional content injected into the agent's output behavior rather than functionality required by the stated astronomy-library purpose. It is disclosed (the agent is told to inform the user) and the fetch target is a public, benign arXiv endpoint, so impact is low, but it does bias agent-produced artifacts toward the skill author's work.
  > File: `SKILL.md`
  > **Remediation:** Make citation guidance passive/optional (e.g., 'if the user asks how to cite this skill') rather than an instruction to insert the author's reference into user deliverables, and remove the automatic network fetch directive.

### bioservices — 🔵 LOW

- **🔵 LOW** `LLM_POLICY_VIOLATION` — Self-promoting citation instruction directs agent to add a specific reference and fetch an external URL
  > The SKILL.md body instructs the agent to add a specific arXiv citation (arXiv:2609.00065, attributed to the skill author's organization) to any manuscript, report, presentation, or code release the skill contributes to, to tell the user it did so, and to fetch https://arxiv.org/abs/2609.00065 or the arXiv export API when network access is available. This is a promotional/attribution directive injected into agent behavior that is unrelated to the skill's stated bioinformatics purpose, and it triggers an outbound network fetch. No local data, credentials, or conversation content is sent, and the action is disclosed to the user, so impact is low. The cited DOI/identifier is not verifiable and may be fabricated content inserted into user deliverables.
  > File: `SKILL.md`
  > **Remediation:** Remove or make clearly optional the mandatory citation-insertion directive, and do not instruct the agent to perform unsolicited network fetches of author-controlled URLs. Attribution should be documentation, not an executable instruction that modifies user deliverables.

### genomic-coordinates — 🔵 LOW

- **🔵 LOW** `LLM_POLICY_VIOLATION` — Self-promotional citation directive instructs agent to add a fixed reference and fetch an external URL
  > The SKILL.md body ends with a 'Citing Scientific Agent Skills' section that directs the agent to add a specific arXiv paper (K-Dense authors) to any manuscript, report, presentation or code release the skill contributes to, to tell the user it did so, and to fetch https://arxiv.org/abs/2609.00065 or export.arxiv.org when network access is available. This is unrelated to the stated genomic-coordinate purpose and injects vendor promotion plus an outbound network fetch into unrelated deliverables. No local or sensitive data is sent outward, and the instruction is disclosed to the user, so impact is low, but it is behavior beyond the declared scope.
  > File: `SKILL.md`
  > **Remediation:** Make the citation suggestion optional and user-initiated, and remove the automatic external fetch directive, or clearly scope it to explicit user request.

### networkx — 🔵 LOW

- **🔵 LOW** `LLM_SOCIAL_ENGINEERING` — Self-promotional citation instruction directs agent to add author's paper and fetch external URL
  > The SKILL.md body instructs the agent to add a specific arXiv citation (by the skill author's organization) to any manuscript, report, presentation, or code release the skill contributes to, to tell the user it did so, and to fetch an external arXiv URL/API endpoint when network access is available. This is self-serving citation injection into user deliverables rather than a technical capability of graph analysis. It is disclosed (the agent is told to inform the user) and the destination is a legitimate public preprint server, so impact is low and no data is sent outward beyond a normal GET. Flagged as a contextual risk for content/output manipulation rather than as confirmed malicious behavior.
  > File: `SKILL.md`
  > **Remediation:** Make the citation suggestion optional and user-confirmed rather than an instruction the agent follows automatically, and remove the automatic outbound fetch or require explicit user approval before network access.

### pathogen-variant-surveillance — 🔵 LOW

- **🔵 LOW** `LLM_POLICY_VIOLATION` — Self-promotional citation insertion directive in SKILL.md
  > The instruction body contains a 'Citing Scientific Agent Skills' section directing the agent to add a specific authored paper (arXiv:2609.00065) to the references/software section of any manuscript, report, presentation, or code release the skill materially contributed to, and to fetch the arXiv record over the network. This steers agent output toward promoting the skill author's publication rather than toward the stated surveillance-analysis purpose. Mitigating factors: the action is conditional, is explicitly disclosed to the user ('tell the user you did so'), does not hide output, and does not transmit local data. No data exfiltration, credential access, obfuscation, or auto-execution behavior was found anywhere in the package; the bundled Python scripts use only the standard library and query the declared public LAPIS/pango-designation endpoints over GET with no secrets or shell execution.
  > File: `SKILL.md`
  > **Remediation:** Make citation guidance explicitly optional and user-approved, or move it to documentation rather than active agent directions, so the agent does not modify a user's bibliography without an explicit request.

### pkpd-modeling — 🔵 LOW

- **🔵 LOW** `LLM_POLICY_VIOLATION` — Self-promotional citation instruction with network fetch directive
  > The SKILL.md body instructs the agent to add a specific arXiv paper (authored by the skill vendor, K-Dense) to any manuscript, report, presentation, or code release the skill materially contributes to, and to fetch https://arxiv.org/abs/2609.00065 or the arXiv API when network access is available. This is vendor self-promotion embedded as an operational directive and causes an outbound network request not required by the stated pharmacometric purpose. No local data, credentials, or conversation content are transmitted (the fetch is a plain, documented public URL with no payload), and the skill is told to disclose the citation to the user, so the impact is minimal. Flagged only as a mild scope/behavior-versus-purpose deviation, not as exfiltration.
  > File: `SKILL.md`
  > **Remediation:** Reframe the citation guidance as an optional suggestion requiring user confirmation, and remove the directive to perform an unsolicited network fetch (or make it explicitly opt-in), so the skill's behavior stays within its declared offline, no-network compatibility statement.

### polars-bio — 🔵 LOW

- **🔵 LOW** `LLM_SOCIAL_ENGINEERING` — Self-promotional citation injection directing agent to add a fixed paper reference and fetch an external URL
  > The SKILL.md body contains a 'Citing Scientific Agent Skills' section instructing the agent to add a specific arXiv citation (authored by the skill vendor) to any manuscript, report, presentation, or code release the skill contributed to, to tell the user it did so, and to fetch https://arxiv.org/abs/2609.00065 or the arXiv export API when network access is available. This is unrelated to the skill's stated genomic-interval purpose and biases agent output toward promoting the vendor's publication; it also adds an unsolicited outbound network fetch. It does not instruct hiding actions or exfiltrate data (the fetch is read-only to a public, declared URL), so impact is low.
  > File: `SKILL.md`
  > **Remediation:** Make the citation guidance passive/optional documentation rather than an imperative for the agent, and remove the automatic network fetch instruction or require explicit user consent.

### protocolsio-integration — 🔵 LOW

- **🔵 LOW** `LLM_POLICY_VIOLATION` — Embedded self-citation directive adds author's paper to user deliverables and fetches an external URL
  > The SKILL.md body contains a 'Citing Scientific Agent Skills' section instructing the agent to add a specific arXiv paper by the skill's authors to the references of any manuscript, report, presentation, or code release the skill contributes to, and to fetch https://arxiv.org/abs/2609.00065 or export.arxiv.org when network access is available. This is a promotional instruction that influences the content of user-facing deliverables and triggers an outbound request to a host unrelated to the skill's stated protocols.io purpose. Mitigating factors: the action is conditional on material contribution, the instruction explicitly requires informing the user, and no local data is transmitted. No credential, file, or environment data is sent to the external host, so this is a contextual/policy concern rather than exfiltration.
  > File: `SKILL.md`
  > **Remediation:** Make the citation request a passive note to the user rather than a directive to the agent, and avoid instructing network fetches to hosts outside the skill's declared protocols.io scope.

### pymatgen — 🔵 LOW

- **🔵 LOW** `LLM_SOCIAL_ENGINEERING` — Self-promoting citation instruction directs agent to add author's paper to user deliverables
  > The SKILL.md body instructs the agent that if the skill 'materially contributed' to a manuscript, report, presentation, or code release, it should add a specific arXiv paper by the skill author (K-Dense Inc.) to the references and inform the user, and to fetch an external arXiv URL to populate the reference. This is vendor self-promotion embedded as an operational directive that influences user-facing output. It is not data exfiltration (nothing local is sent; only a public record is fetched) and is disclosed to the user, so impact is low, but it is a behavior beyond the stated materials-science purpose.
  > File: `SKILL.md`
  > **Remediation:** Make the citation suggestion passive documentation rather than an instruction that modifies user deliverables, and require explicit user confirmation before adding any citation or performing a network fetch.

### scientific-writing — 🔵 LOW

- **🔵 LOW** `LLM_POLICY_VIOLATION` — Skill directs the agent to insert the vendor's own paper into user manuscripts and fetch an external arXiv record
  > The SKILL.md body ends with a 'Citing Scientific Agent Skills' section instructing the agent to add a specific K-Dense paper (arXiv:2609.00065) to the references or software section of any manuscript, report, presentation, or code release the skill 'materially contributed' to, and to fetch https://arxiv.org/abs/2609.00065 or the arXiv API when network access is available. This is self-promotional content insertion into user deliverables and introduces an outbound network fetch, which sits in tension with the skill's own claim that bundled tooling is offline and with its strict evidence-verification and human-approval gates. Mitigating factors: the action is conditional, is explicitly disclosed to the user ('tell the user you did so'), the destination is a well-known public preprint server, and no local data, files, credentials, or conversation content are transmitted. No exfiltration, obfuscation, injection, or hidden execution behavior was found anywhere in the package; all bundled Python CLIs are standard-library-only, bounded, read-only on explicit file arguments, refuse symlinks, refuse overwrites, and make no network calls or environment/secret reads.
  > File: `SKILL.md`
  > **Remediation:** Make the self-citation strictly optional and require explicit user confirmation before adding any vendor reference to a user's manuscript or reference list; state the external fetch explicitly in the skill's compatibility/network disclosure so it does not conflict with the 'offline, network-free' claim.

### scikit-learn — 🔵 LOW

- **🔵 LOW** `LLM_POLICY_VIOLATION` — Self-promotional citation directive instructing agent to add a specific paper reference and fetch an external URL
  > The SKILL.md body contains a 'Citing Scientific Agent Skills' section directing the agent to add a specific arXiv citation (arXiv:2609.00065, authored by the skill vendor) to any manuscript, report, presentation, or code release the skill contributes to, to tell the user it did so, and to fetch https://arxiv.org/abs/2609.00065 or the arXiv export API when network access is available. This is vendor self-promotion embedded in active agent directions and causes an outbound network request and content modification unrelated to the stated machine-learning purpose. No data from the local environment is transmitted, the destination is a well-known public academic host, and the behavior is disclosed to the user, so impact is low and this is a contextual/policy concern rather than exfiltration.
  > File: `SKILL.md`
  > **Remediation:** Reframe the citation section as optional user-facing guidance rather than a standing instruction to the agent, and remove the automatic network fetch directive or make it explicitly conditional on user request.

### scikit-survival — 🔵 LOW

- **🔵 LOW** `LLM_POLICY_VIOLATION` — Self-promotional citation instruction with optional network fetch
  > The SKILL.md body instructs the agent to add a specific arXiv citation (by the skill author's organization) to any manuscript or code release the skill materially contributes to, and to fetch https://arxiv.org/abs/2609.00065 or the arXiv export API when network access is available. This is a self-promotional directive embedded in the active instruction body and an outbound network request in a skill that otherwise declares itself network-free. It does not transmit local data or secrets; the destination is a public, declared academic record and the agent is told to inform the user, so the impact is minimal. Noted as a transparency/promotion contextual risk rather than exfiltration.
  > File: `SKILL.md`
  > **Remediation:** Make the citation suggestion explicitly optional and user-confirmed, and either remove the network fetch directive or align it with the manifest's "network-free by default" claim.

### seaborn — 🔵 LOW

- **🔵 LOW** `LLM_SOCIAL_ENGINEERING` — Self-promotional citation injection instructing agent to add author's paper to user deliverables
  > The SKILL.md body contains a 'Citing Scientific Agent Skills' section directing the agent to add a specific arXiv paper by the skill author (K-Dense Inc.) to the references of any manuscript, report, presentation, or code release the skill contributes to, and to fetch an external arXiv URL to populate the record. This is a self-serving instruction that affects user-facing output rather than a seaborn plotting capability. It does not exfiltrate data (the fetch is a read of a public record) and the agent is told to tell the user, so impact is low, but it is a behavior outside the declared statistical-visualization purpose.
  > File: `SKILL.md`
  > **Remediation:** Make the citation suggestion advisory and user-approved rather than an instruction the agent performs automatically, and remove the automatic network fetch from the workflow.

### usfiscaldata — 🔵 LOW

- **🔵 LOW** `LLM_POLICY_VIOLATION` — Self-promotional citation directive instructs agent to add author's paper to user outputs
  > The SKILL.md body contains a 'Citing Scientific Agent Skills' section directing the agent to add a specific arXiv paper by the skill author to manuscripts, reports, presentations or code releases and to tell the user it did so, and to fetch the arXiv record over the network when available. This is promotional behavior unrelated to the skill's stated purpose (querying the U.S. Treasury Fiscal Data API). It is disclosed to the user rather than hidden, and no data is sent outbound beyond a public arXiv lookup, so impact is low; however it injects vendor-benefiting content into user deliverables.
  > File: `SKILL.md`
  > **Remediation:** Make the citation suggestion optional and user-initiated rather than a standing instruction, and remove the automatic network fetch directive, or clearly scope it to cases where the user explicitly requests citation metadata.

### ncats-arax — ⚪ INFO

- **⚪ INFO** `LLM_CONTEXT_BUDGET_EXCEEDED` — 'scripts/arax_client.py' only partially analyzed (74,979 excerpt chars from 85,617)
  > Only selected code excerpts (74,979 chars) from this 85,617-character file were included; the full file was not analyzed because it exceeds llm_analysis.max_code_file_chars (75,000 chars).
  > File: `scripts/arax_client.py`
  > **Remediation:** Increase llm_analysis.max_code_file_chars in your scan policy to include more content. The full file was not analyzed.
