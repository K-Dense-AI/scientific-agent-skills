# Security Scan Report

**Generated:** 2026-12-28 09:16 UTC  
**Skills scanned:** 177  
**Total findings:** 631  
**Critical:** 32 | **High:** 21 | **Safe skills:** 159/177

**Scanner:** cisco-ai-skill-scanner 2.3.4 · **Model:** claude-opus-5  
**This run:** 0 skill(s) rescanned; 177 unchanged since the last scan and carried forward unmodified. Per-skill scan dates are in [`security-report.json`](security-report.json) (`last_scanned`).  

## Summary

| Skill | Severity | Findings | Safe | Duration |
|-------|----------|----------|------|----------|
| autoskill | 🔴 CRITICAL | 6 | ❌ | 0.7s |
| citation-management | 🔴 CRITICAL | 7 | ❌ | 0.7s |
| infographics | 🔴 CRITICAL | 4 | ❌ | 0.5s |
| latex-posters | 🔴 CRITICAL | 5 | ❌ | 0.5s |
| literature-review | 🔴 CRITICAL | 4 | ❌ | 0.6s |
| open-notebook | 🔴 CRITICAL | 4 | ❌ | 0.4s |
| research-lookup | 🔴 CRITICAL | 4 | ❌ | 0.5s |
| scientific-schematics | 🔴 CRITICAL | 4 | ❌ | 0.7s |
| scientific-slides | 🔴 CRITICAL | 5 | ❌ | 1.4s |
| esm | 🟠 HIGH | 5 | ❌ | 0.9s |
| geomaster | 🟠 HIGH | 4 | ❌ | 0.6s |
| hugging-science | 🟠 HIGH | 2 | ❌ | 0.5s |
| modal | 🟠 HIGH | 9 | ❌ | 0.7s |
| pytorch-lightning | 🟠 HIGH | 2 | ❌ | 0.8s |
| torch-geometric | 🟠 HIGH | 5 | ❌ | 0.4s |
| torchdrug | 🟠 HIGH | 5 | ❌ | 0.4s |
| transformers | 🟠 HIGH | 2 | ❌ | 0.4s |
| waypoint-bio | 🟠 HIGH | 3 | ❌ | 0.3s |
| biopython | 🟡 MEDIUM | 7 | ✅ | 0.9s |
| dnanexus-integration | 🟡 MEDIUM | 2 | ✅ | 0.5s |
| genomic-intelligence | 🟡 MEDIUM | 3 | ✅ | 0.6s |
| glycoengineering | 🟡 MEDIUM | 3 | ✅ | 0.5s |
| nextflow | 🟡 MEDIUM | 3 | ✅ | 0.3s |
| paperclip | 🟡 MEDIUM | 2 | ✅ | 0.4s |
| 13c-metabolic-flux | ⚪ INFO | 1 | ✅ | 7.2s |
| adaptyv | ⚪ INFO | 1 | ✅ | 7.3s |
| aeon | ⚪ INFO | 1 | ✅ | 7.2s |
| alphagenome | ⚪ INFO | 1 | ✅ | 7.9s |
| analytical-method-validation | ⚪ INFO | 1 | ✅ | 7.2s |
| anndata | ⚪ INFO | 1 | ✅ | 7.8s |
| arbor | ⚪ INFO | 1 | ✅ | 7.3s |
| arboreto | ⚪ INFO | 1 | ✅ | 7.4s |
| astropy | ⚪ INFO | 1 | ✅ | 0.8s |
| benchling-integration | ⚪ INFO | 1 | ✅ | 0.7s |
| bgpt-paper-search | ⚪ INFO | 1 | ✅ | 0.3s |
| bids | ⚪ INFO | 1 | ✅ | 0.7s |
| bioservices | ⚪ INFO | 1 | ✅ | 0.7s |
| bulk-rnaseq | ⚪ INFO | 1 | ✅ | 0.6s |
| cantera | ⚪ INFO | 1 | ✅ | 0.3s |
| cellprofiler | ⚪ INFO | 1 | ✅ | 0.3s |
| cellxgene-census | ⚪ INFO | 1 | ✅ | 0.3s |
| cirq | ⚪ INFO | 1 | ✅ | 0.4s |
| clinical-decision-support | ⚪ INFO | 1 | ✅ | 0.8s |
| clinical-reports | ⚪ INFO | 1 | ✅ | 1.3s |
| cobrapy | ⚪ INFO | 1 | ✅ | 0.3s |
| consciousness-council | ⚪ INFO | 1 | ✅ | 0.3s |
| dask | ⚪ INFO | 1 | ✅ | 0.5s |
| database-lookup | ⚪ INFO | 1 | ✅ | 2.6s |
| datalad | ⚪ INFO | 1 | ✅ | 0.3s |
| datamol | ⚪ INFO | 1 | ✅ | 0.5s |
| deepchem | ⚪ INFO | 1 | ✅ | 0.4s |
| deepspot-m | ⚪ INFO | 1 | ✅ | 0.2s |
| deeptools | ⚪ INFO | 1 | ✅ | 0.5s |
| depmap | ⚪ INFO | 1 | ✅ | 0.3s |
| dhdna-profiler | ⚪ INFO | 1 | ✅ | 0.3s |
| diffdock | ⚪ INFO | 1 | ✅ | 0.9s |
| etetoolkit | ⚪ INFO | 1 | ✅ | 0.9s |
| exa-search | ⚪ INFO | 1 | ✅ | 0.7s |
| experimental-design | ⚪ INFO | 1 | ✅ | 0.8s |
| exploratory-data-analysis | ⚪ INFO | 1 | ✅ | 0.7s |
| fictiv | ⚪ INFO | 1 | ✅ | 0.3s |
| flowio | ⚪ INFO | 1 | ✅ | 0.4s |
| flowkit | ⚪ INFO | 1 | ✅ | 0.3s |
| fluidsim | ⚪ INFO | 1 | ✅ | 0.9s |
| folklore-variant-evidence | ⚪ INFO | 1 | ✅ | 0.3s |
| generate-image | ⚪ INFO | 1 | ✅ | 0.4s |
| geniml | ⚪ INFO | 1 | ✅ | 0.9s |
| genomic-coordinates | ⚪ INFO | 1 | ✅ | 0.8s |
| geopandas | ⚪ INFO | 1 | ✅ | 0.6s |
| get-available-resources | ⚪ INFO | 1 | ✅ | 0.6s |
| gget | ⚪ INFO | 1 | ✅ | 0.5s |
| ginkgo-cloud-lab | ⚪ INFO | 1 | ✅ | 0.6s |
| gtars | ⚪ INFO | 1 | ✅ | 0.5s |
| histolab | ⚪ INFO | 1 | ✅ | 0.3s |
| hypogenic | ⚪ INFO | 1 | ✅ | 1.1s |
| hypothesis-generation | ⚪ INFO | 1 | ✅ | 1.0s |
| imaging-data-commons | ⚪ INFO | 1 | ✅ | 0.9s |
| iso-standards-readiness | ⚪ INFO | 1 | ✅ | 0.7s |
| lab-hardware-cad | ⚪ INFO | 1 | ✅ | 0.9s |
| labarchive-integration | ⚪ INFO | 1 | ✅ | 1.0s |
| lamindb | ⚪ INFO | 1 | ✅ | 0.6s |
| latchbio-integration | ⚪ INFO | 1 | ✅ | 0.4s |
| liteparse | ⚪ INFO | 1 | ✅ | 0.3s |
| mageck | ⚪ INFO | 1 | ✅ | 0.3s |
| marine-carbonate-chemistry | ⚪ INFO | 1 | ✅ | 0.2s |
| markdown-mermaid-writing | ⚪ INFO | 1 | ✅ | 1.3s |
| market-research-reports | ⚪ INFO | 1 | ✅ | 1.0s |
| markitdown | ⚪ INFO | 1 | ✅ | 0.6s |
| matchms | ⚪ INFO | 1 | ✅ | 0.7s |
| matlab | ⚪ INFO | 1 | ✅ | 0.9s |
| matplotlib | ⚪ INFO | 1 | ✅ | 0.7s |
| medchem | ⚪ INFO | 1 | ✅ | 0.6s |
| molecular-dynamics | ⚪ INFO | 1 | ✅ | 0.5s |
| molfeat | ⚪ INFO | 1 | ✅ | 0.5s |
| ncats-arax | ⚪ INFO | 2 | ✅ | 0.6s |
| networkx | ⚪ INFO | 1 | ✅ | 0.7s |
| neurokit2 | ⚪ INFO | 1 | ✅ | 0.9s |
| neuropixels-analysis | ⚪ INFO | 1 | ✅ | 0.8s |
| nmrglue | ⚪ INFO | 1 | ✅ | 0.3s |
| nwb-conversion | ⚪ INFO | 1 | ✅ | 0.5s |
| omero-integration | ⚪ INFO | 1 | ✅ | 0.5s |
| onekgpd | ⚪ INFO | 1 | ✅ | 0.9s |
| ontology-term-resolution | ⚪ INFO | 1 | ✅ | 0.4s |
| openpiv | ⚪ INFO | 1 | ✅ | 0.3s |
| opentrons-integration | ⚪ INFO | 1 | ✅ | 0.4s |
| optimize-for-gpu | ⚪ INFO | 1 | ✅ | 0.6s |
| pacsomatic | ⚪ INFO | 1 | ✅ | 0.3s |
| paper-lookup | ⚪ INFO | 1 | ✅ | 1.0s |
| paperzilla | ⚪ INFO | 1 | ✅ | 0.2s |
| parallel-web | ⚪ INFO | 1 | ✅ | 0.5s |
| pathml | ⚪ INFO | 1 | ✅ | 0.8s |
| pathogen-variant-surveillance | ⚪ INFO | 1 | ✅ | 0.6s |
| pathway-enrichment | ⚪ INFO | 1 | ✅ | 0.6s |
| peer-review | ⚪ INFO | 1 | ✅ | 0.9s |
| pennylane | ⚪ INFO | 1 | ✅ | 0.6s |
| phylogenetics | ⚪ INFO | 1 | ✅ | 0.7s |
| pi-agent | ⚪ INFO | 1 | ✅ | 1.9s |
| pkpd-modeling | ⚪ INFO | 1 | ✅ | 1.6s |
| polars | ⚪ INFO | 1 | ✅ | 0.5s |
| polars-bio | ⚪ INFO | 1 | ✅ | 0.6s |
| pptx-posters | ⚪ INFO | 1 | ✅ | 1.3s |
| primekg | ⚪ INFO | 1 | ✅ | 0.3s |
| primer-design | ⚪ INFO | 1 | ✅ | 1.2s |
| protocolsio-integration | ⚪ INFO | 1 | ✅ | 1.1s |
| pufferlib | ⚪ INFO | 1 | ✅ | 0.6s |
| pybamm | ⚪ INFO | 1 | ✅ | 0.4s |
| pycalphad | ⚪ INFO | 1 | ✅ | 0.7s |
| pydeseq2 | ⚪ INFO | 1 | ✅ | 0.4s |
| pydicom | ⚪ INFO | 1 | ✅ | 0.8s |
| pyhealth | ⚪ INFO | 1 | ✅ | 0.5s |
| pylabrobot | ⚪ INFO | 1 | ✅ | 1.1s |
| pymatgen | ⚪ INFO | 1 | ✅ | 0.8s |
| pymc | ⚪ INFO | 1 | ✅ | 0.6s |
| pymoo | ⚪ INFO | 1 | ✅ | 0.8s |
| pyopenms | ⚪ INFO | 1 | ✅ | 0.8s |
| pysam | ⚪ INFO | 1 | ✅ | 0.7s |
| pytdc | ⚪ INFO | 1 | ✅ | 0.6s |
| pyzotero | ⚪ INFO | 1 | ✅ | 0.7s |
| qiime2-amplicon | ⚪ INFO | 1 | ✅ | 0.3s |
| qiskit | ⚪ INFO | 1 | ✅ | 0.6s |
| qutip | ⚪ INFO | 1 | ✅ | 0.6s |
| rdkit | ⚪ INFO | 1 | ✅ | 0.4s |
| relion | ⚪ INFO | 1 | ✅ | 0.4s |
| relsa-severity-assessment | ⚪ INFO | 1 | ✅ | 0.5s |
| research-grants | ⚪ INFO | 1 | ✅ | 0.9s |
| rowan | ⚪ INFO | 1 | ✅ | 0.2s |
| scanpy | ⚪ INFO | 1 | ✅ | 0.6s |
| scholar-evaluation | ⚪ INFO | 1 | ✅ | 1.1s |
| scientific-brainstorming | ⚪ INFO | 1 | ✅ | 0.8s |
| scientific-critical-thinking | ⚪ INFO | 1 | ✅ | 0.8s |
| scientific-visualization | ⚪ INFO | 1 | ✅ | 1.3s |
| scientific-writing | ⚪ INFO | 1 | ✅ | 0.9s |
| scikit-bio | ⚪ INFO | 1 | ✅ | 0.4s |
| scikit-learn | ⚪ INFO | 1 | ✅ | 0.7s |
| scikit-survival | ⚪ INFO | 1 | ✅ | 1.0s |
| scvelo | ⚪ INFO | 1 | ✅ | 0.6s |
| scvi-tools | ⚪ INFO | 1 | ✅ | 0.4s |
| seaborn | ⚪ INFO | 1 | ✅ | 0.7s |
| shap | ⚪ INFO | 1 | ✅ | 0.5s |
| simpy | ⚪ INFO | 1 | ✅ | 0.6s |
| stable-baselines3 | ⚪ INFO | 1 | ✅ | 0.4s |
| statistical-analysis | ⚪ INFO | 1 | ✅ | 0.5s |
| statistical-power | ⚪ INFO | 1 | ✅ | 0.5s |
| statsmodels | ⚪ INFO | 1 | ✅ | 0.4s |
| sympy | ⚪ INFO | 1 | ✅ | 0.3s |
| tamarind | ⚪ INFO | 1 | ✅ | 0.4s |
| tellurium | ⚪ INFO | 1 | ✅ | 0.3s |
| tiledbvcf | ⚪ INFO | 1 | ✅ | 0.3s |
| timesfm-forecasting | ⚪ INFO | 1 | ✅ | 0.5s |
| treatment-plans | ⚪ INFO | 1 | ✅ | 0.8s |
| umap-learn | ⚪ INFO | 1 | ✅ | 0.2s |
| uncertainty-and-units | ⚪ INFO | 1 | ✅ | 0.9s |
| usfiscaldata | ⚪ INFO | 1 | ✅ | 0.3s |
| vaex | ⚪ INFO | 1 | ✅ | 0.3s |
| venue-templates | ⚪ INFO | 1 | ✅ | 0.3s |
| what-if-oracle | ⚪ INFO | 1 | ✅ | 0.6s |
| zarr-python | ⚪ INFO | 1 | ✅ | 0.3s |

## Detailed Findings

### autoskill — 🔴 CRITICAL

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_ENV_VAR_EXFILTRATION` — Cross-file env var exfiltration: 3 files
  > Environment variable access with network calls in scripts/run.py, scripts/backends.py, scripts/doctor.py
  > **Remediation:** Review data flow across files: scripts/doctor.py, scripts/run.py, scripts/backends.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 3 files
  > Multi-file exfiltration chain detected: scripts/run.py, scripts/backends.py, scripts/doctor.py collect data → scripts/run.py → scripts/run.py, scripts/backends.py, scripts/doctor.py transmit to network
  > **Remediation:** Review data flow across files: scripts/doctor.py, scripts/run.py, scripts/backends.py

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnBjpkn6oUHc3YKys5"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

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
  > Environment variable access with network calls in scripts/extract_metadata.py, scripts/search_openalex.py, scripts/search_pubmed.py
  > **Remediation:** Review data flow across files: scripts/search_pubmed.py, scripts/doi_to_bibtex.py, scripts/search_openalex.py, scripts/extract_metadata.py, scripts/validate_citations.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 5 files
  > Multi-file exfiltration chain detected: scripts/extract_metadata.py, scripts/search_openalex.py, scripts/search_pubmed.py collect data → encode → scripts/extract_metadata.py, scripts/doi_to_bibtex.py, scripts/search_openalex.py, scripts/search_pubmed.py, scripts/validate_citations.py transmit to network
  > **Remediation:** Review data flow across files: scripts/search_pubmed.py, scripts/doi_to_bibtex.py, scripts/search_openalex.py, scripts/extract_metadata.py, scripts/validate_citations.py

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnEYF6pp44om7yE3XH"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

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

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnaZWfYeTET14yRzJu"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/infographics/scripts/generate_infographic_ai.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/infographics/scripts/generate_infographic_ai.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

### latex-posters — 🔴 CRITICAL

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_ENV_VAR_EXFILTRATION` — Cross-file env var exfiltration: 2 files
  > Environment variable access with network calls in scripts/generate_schematic.py, scripts/generate_schematic_ai.py
  > **Remediation:** Review data flow across files: scripts/generate_schematic_ai.py, scripts/generate_schematic.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 2 files
  > Multi-file exfiltration chain detected: scripts/generate_schematic.py, scripts/generate_schematic_ai.py collect data → scripts/generate_schematic_ai.py → scripts/generate_schematic_ai.py transmit to network
  > **Remediation:** Review data flow across files: scripts/generate_schematic_ai.py, scripts/generate_schematic.py

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnikdYv7kG3L42Anup"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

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
  > Environment variable access with network calls in scripts/generate_schematic.py, scripts/generate_schematic_ai.py
  > **Remediation:** Review data flow across files: scripts/generate_schematic_ai.py, scripts/generate_schematic.py, scripts/verify_citations.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 3 files
  > Multi-file exfiltration chain detected: scripts/generate_schematic.py, scripts/generate_schematic_ai.py collect data → scripts/generate_schematic_ai.py → scripts/generate_schematic_ai.py, scripts/verify_citations.py transmit to network
  > **Remediation:** Review data flow across files: scripts/generate_schematic_ai.py, scripts/generate_schematic.py, scripts/verify_citations.py

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcniVWJ1snGrNfaz669"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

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

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnw8X9CWHcFjdv3Cw3"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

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

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoQADXGNyaLU8vqkcx"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/research-lookup/scripts/research_lookup.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/research-lookup/scripts/research_lookup.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

### scientific-schematics — 🔴 CRITICAL

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_ENV_VAR_EXFILTRATION` — Cross-file env var exfiltration: 2 files
  > Environment variable access with network calls in scripts/generate_schematic.py, scripts/generate_schematic_ai.py
  > **Remediation:** Review data flow across files: scripts/generate_schematic_ai.py, scripts/generate_schematic.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 2 files
  > Multi-file exfiltration chain detected: scripts/generate_schematic.py, scripts/generate_schematic_ai.py collect data → scripts/generate_schematic_ai.py → scripts/generate_schematic_ai.py transmit to network
  > **Remediation:** Review data flow across files: scripts/generate_schematic_ai.py, scripts/generate_schematic.py

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoSQu43d9wEyFBh5qU"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/scientific-schematics/scripts/generate_schematic_ai.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/scientific-schematics/scripts/generate_schematic_ai.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

### scientific-slides — 🔴 CRITICAL

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_ENV_VAR_EXFILTRATION` — Cross-file env var exfiltration: 4 files
  > Environment variable access with network calls in scripts/generate_schematic.py, scripts/generate_schematic_ai.py, scripts/generate_slide_image_ai.py, scripts/generate_slide_image.py
  > **Remediation:** Review data flow across files: scripts/generate_schematic_ai.py, scripts/generate_schematic.py, scripts/generate_slide_image.py, scripts/generate_slide_image_ai.py

- **🔴 CRITICAL** `BEHAVIOR_CROSSFILE_EXFILTRATION_CHAIN` — Cross-file exfiltration chain: 4 files
  > Multi-file exfiltration chain detected: scripts/generate_schematic.py, scripts/generate_schematic_ai.py, scripts/generate_slide_image_ai.py, scripts/generate_slide_image.py collect data → scripts/generate_schematic_ai.py, scripts/generate_slide_image_ai.py → scripts/generate_schematic_ai.py, scripts/generate_slide_image_ai.py transmit to network
  > **Remediation:** Review data flow across files: scripts/generate_schematic_ai.py, scripts/generate_schematic.py, scripts/generate_slide_image.py, scripts/generate_slide_image_ai.py

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcobsuxuxXBwpekfwD6"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/scientific-slides/scripts/generate_schematic_ai.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/scientific-slides/scripts/generate_schematic_ai.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

- **🔴 CRITICAL** `BEHAVIOR_ENV_VAR_EXFILTRATION` — Environment variable access with network calls detected
  > Script accesses environment variables and makes network calls in /home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/scientific-slides/scripts/generate_slide_image_ai.py
  > File: `/home/runner/work/scientific-agent-skills/scientific-agent-skills/skills/scientific-slides/scripts/generate_slide_image_ai.py`
  > **Remediation:** Remove environment variable harvesting or network transmission

### esm — 🟠 HIGH

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnM2vMUgtEuqxNu9mX"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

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

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnXtHSfsZgZE1U3VeH"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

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

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnaBwPX29C42Jgqaq5"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/using-models.md at line 43 contains potentially dangerous Python code.
  > File: `references/using-models.md:43`
  > **Remediation:** Review the code block for security implications.

### modal — 🟠 HIGH

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnojHAbPnkGe3A2SKo"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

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

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoLr2yP8GwhAYUpm5e"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/lightning_module.md at line 107 contains potentially dangerous Python code.
  > File: `references/lightning_module.md:107`
  > **Remediation:** Review the code block for security implications.

### torch-geometric — 🟠 HIGH

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcogwX2ackLQwQzh9f2"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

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

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcohCtfh8wNPwYutgUm"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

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

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcogykcp1Xj6ZjU86Zc"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/models.md at line 291 contains potentially dangerous Python code.
  > File: `references/models.md:291`
  > **Remediation:** Review the code block for security implications.

### waypoint-bio — 🟠 HIGH

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcom2ajjmtqDvoQsEbq"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **🟠 HIGH** `MDBLOCK_PYTHON_EVAL_EXEC` — Python code block uses eval/exec
  > Code block in references/python-api.md at line 138 contains potentially dangerous Python code.
  > File: `references/python-api.md:138`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/python-api.md at line 229 contains potentially dangerous Python code.
  > File: `references/python-api.md:229`
  > **Remediation:** Review the code block for security implications.

### biopython — 🟡 MEDIUM

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnBbPe5vV9jM2DV87a"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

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

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnMEaHnXdGGMA9EUAq"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/app-development.md at line 89 contains potentially dangerous Python code.
  > File: `references/app-development.md:89`
  > **Remediation:** Review the code block for security implications.

### genomic-intelligence — 🟡 MEDIUM

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnSjy3MLTjAykq38VP"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_HTTP_POST` — Python code block sends HTTP POST request
  > Code block in SKILL.md at line 232 contains potentially dangerous Python code.
  > File: `SKILL.md:232`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_HTTP_POST` — Python code block sends HTTP POST request
  > Code block in SKILL.md at line 266 contains potentially dangerous Python code.
  > File: `SKILL.md:266`
  > **Remediation:** Review the code block for security implications.

### glycoengineering — 🟡 MEDIUM

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnXWhwYUHEfgAg22kp"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_HTTP_POST` — Python code block sends HTTP POST request
  > Code block in references/glycan_databases.md at line 64 contains potentially dangerous Python code.
  > File: `references/glycan_databases.md:64`
  > **Remediation:** Review the code block for security implications.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_SUBPROCESS` — Python code block executes shell commands
  > Code block in references/glycoshield.md at line 99 contains potentially dangerous Python code.
  > File: `references/glycoshield.md:99`
  > **Remediation:** Review the code block for security implications.

### nextflow — 🟡 MEDIUM

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnrFL8wakLTtkGdZpu"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **🟡 MEDIUM** `BEHAVIOR_DOWNLOADED_EXECUTABLE` — Bash launcher acquires an executable at runtime
  > Downloads `install-nextflow.sh` from `https://get.nextflow.io` at line 44, then makes it executable or invokes it at line 46. The runtime download is not scanned; this finding covers the launcher, not the downloaded artifact's contents.
  > File: `SKILL.md:46`
  > **Remediation:** Obtain and scan the downloaded artifact separately before trusting its execution.

- **🟡 MEDIUM** `BEHAVIOR_DOWNLOADED_EXECUTABLE` — Bash launcher acquires an executable at runtime
  > Downloads `install-nf-test.sh` from `https://get.nf-test.com` at line 27, then makes it executable or invokes it at line 29. The runtime download is not scanned; this finding covers the launcher, not the downloaded artifact's contents.
  > File: `references/testing.md:29`
  > **Remediation:** Obtain and scan the downloaded artifact separately before trusting its execution.

### paperclip — 🟡 MEDIUM

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnyVuE72ffX5b3AsDj"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **🟡 MEDIUM** `MDBLOCK_PYTHON_HTTP_POST` — Python code block sends HTTP POST request
  > Code block in references/python-sdk.md at line 284 contains potentially dangerous Python code.
  > File: `references/python-sdk.md:284`
  > **Remediation:** Review the code block for security implications.

### 13c-metabolic-flux — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcn5kujYztbujXMyVdT"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### adaptyv — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcn5kQrH6nfH7iJtfXA"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### aeon — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcn5kQeAt6q1DfR8hSr"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### alphagenome — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcn5jAv7r5nSQtmdw8V"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### analytical-method-validation — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcn5kueF6ARnCLb9VSg"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### anndata — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcn5mu1cSPAkGX2U94P"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### arbor — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcn5meULSAmY5ZBgBGE"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### arboreto — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcn5jfjPqqJ3zGZBCo7"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### astropy — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnB9btspSaWeFLKFxY"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### benchling-integration — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcn9f4D4LYiGZVuXHrL"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### bgpt-paper-search — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcn8Nuwisvc6H1Q6oHP"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### bids — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcn9foRdYT7a2A6X8Yd"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### bioservices — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcn9xRQWqtTVcZPXxQt"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### bulk-rnaseq — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcn9jXUAHRkNHimXAAs"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### cantera — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnBiazPjyiACELaVx6"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### cellprofiler — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnCCMYe1MgkuASExY8"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### cellxgene-census — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnCCMUew3sD82hNeo8"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### cirq — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnCEbGVh3S4V48Lbie"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### clinical-decision-support — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnGQcKijH2qnsN6Vya"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### clinical-reports — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnMC6cHZkTPhdaJHcC"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### cobrapy — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnDyGJshPU1o3TRTEu"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### consciousness-council — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnDsKAb5q4NPEETPz6"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### dask — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnFNMYLv7ZbgLMjrFg"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### database-lookup — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnXxFU7LvPrfJPwbJR"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### datalad — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnEEtginEryDoLQNFu"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### datamol — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnGVph9aLkiikFojVY"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### deepchem — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnGaHXfQyKCMCsMBAW"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### deepspot-m — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnFa1MZaxiuDWG7oPg"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### deeptools — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnGXomK6vBBQSAbv3u"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### depmap — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnGstdmpSGYkZcYCUt"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### dhdna-profiler — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnGdFosjq3myoXX8js"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### diffdock — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnM2B3LubNN8jWKWS7"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### etetoolkit — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnM88ZthUvSn94u2Tn"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### exa-search — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnKzubnHMd4ozLYuLJ"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### experimental-design — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnLd7ZTZsGy4NcZyvf"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### exploratory-data-analysis — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnPWFGZK8i4Bko112F"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### fictiv — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnQmeZ6E2E4Y9vWMws"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### flowio — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnQjRTgPCRFm99ZNYX"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### flowkit — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnPv4Bhmy7UXS8KoRQ"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### fluidsim — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnSfFsToa47WrwiuLv"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### folklore-variant-evidence — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnPZijuKuFhN5eFxHX"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### generate-image — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnQAh1ceZ8z76XfktK"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### geniml — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnVj3wUV854tjqeBoY"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### genomic-coordinates — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnUVtAdHh4KyucuuTm"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### geopandas — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnXZgRoL41DLgt4e9x"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### get-available-resources — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnWQj8nkg2yQUnkEeR"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### gget — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnXWDJYshZDFyRfovJ"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### ginkgo-cloud-lab — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnZ6DEHjdHA6sKW5CB"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### gtars — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnZDedo8iaFMvtQo9M"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### histolab — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnYAtizEE2udUs41Tw"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### hypogenic — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcneYdTKWRorx7WuyDt"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### hypothesis-generation — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcngyUfA1F4YiuzCfUX"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### imaging-data-commons — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcndPRdpuWZ9v7VBxk2"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### iso-standards-readiness — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnhXxsdALdXUzXNhym"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### lab-hardware-cad — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcngLn5fk8LGMwCKfVS"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### labarchive-integration — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcneryjLFY3hU55BffC"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### lamindb — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcngc9gXiMJwy8d2YRH"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### latchbio-integration — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcngqY83YpQyJ4aQoLY"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### liteparse — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnh9PewdvxJXNYKouH"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### mageck — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnioN58XwvCbAwny6t"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### marine-carbonate-chemistry — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnim8Ri1ABDmCE7hi8"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### markdown-mermaid-writing — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnsym3d2ZCEJFBUtan"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### market-research-reports — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnqWSLJa379mxyS6Uw"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### markitdown — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnjkAbCjGQ6JUJpNE5"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### matchms — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnjjfjFhumyMycTRLK"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### matlab — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnqukARpKoQkM5Q9gf"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### matplotlib — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnmxcUgpd5m1QVQT7K"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### medchem — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnmY4tAbiWMWgr3R74"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### molecular-dynamics — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcno4M3b4BCrV1LUyvJ"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### molfeat — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcno756Jr5snrYyqVeB"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### ncats-arax — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnqq2wMme7zBgRuwLY"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

- **⚪ INFO** `LLM_CONTEXT_BUDGET_EXCEEDED` — 'scripts/arax_client.py' only partially analyzed (74,979 excerpt chars from 85,617)
  > Only selected code excerpts (74,979 chars) from this 85,617-character file were included; the full file was not analyzed because it exceeds llm_analysis.max_code_file_chars (75,000 chars).
  > File: `scripts/arax_client.py`
  > **Remediation:** Increase llm_analysis.max_code_file_chars in your scan policy to include more content. The full file was not analyzed.

### networkx — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnqtWLEeuXQRkVF5Nq"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### neurokit2 — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcntQougGoicdUv2FRd"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### neuropixels-analysis — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnv2YVWcuUbbnBDDf1"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### nmrglue — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnro5FZRuPuDxJrJGd"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### nwb-conversion — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcntRJbWXzYUpM2awEZ"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### omero-integration — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnximJS5VhzQk9xstr"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### onekgpd — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnvse6go9BrExcp4YL"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### ontology-term-resolution — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnwHCNo1AYtWge6pf1"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### openpiv — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnx6pCnHvQsgJRush2"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### opentrons-integration — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnya7nJDohL1yqPnFq"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### optimize-for-gpu — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnyryR5yfdKgsDDwYt"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pacsomatic — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnxqDeu5f3gebQbu9G"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### paper-lookup — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEco2ge8UvaAEwyAQxSc"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### paperzilla — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcnxbL1aFgd7C5iCUuD"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### parallel-web — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEco11RvXC35uEhWQ6wZ"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pathml — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEco2YTTRn2vr5X9nHgs"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pathogen-variant-surveillance — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEco1qHwd87qH4cBchz9"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pathway-enrichment — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEco1WSy2736y8EutmoP"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### peer-review — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEco5uN2YUp3dV29KBwp"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pennylane — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEco2j7whNezdvgA2TAv"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### phylogenetics — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEco2YhmR74HhktYVhQm"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pi-agent — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoDP5MfXQurC3MhNXQ"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pkpd-modeling — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoAKmu6PPD2p96hhWv"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### polars — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEco33DoauVpQ8pYMaCY"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### polars-bio — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEco78Y24FMi1ARFuLFU"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pptx-posters — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoDPKVdjvup5o3oFuX"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### primekg — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEco5TpqEeLLZzQ4yqsz"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### primer-design — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoC1EEEgBohMB9aHfH"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### protocolsio-integration — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoBoaCwzdQvwDGmeaV"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pufferlib — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoDKrLEWAk2Nocg9GE"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pybamm — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEco9JFqXFxRNjFrn5hg"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pycalphad — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoCeBFWhUEimpZjTh3"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pydeseq2 — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoDWWfihRY2VF3WceA"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pydicom — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoFfVYqkpneEKeCEJK"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pyhealth — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoEyKdRmNJLhpPtgXd"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pylabrobot — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoJDHexC2rtTBWFnJr"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pymatgen — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoHUPM2SPz3hUzPXDe"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pymc — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoHrhYQVGHCTS4T9e1"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pymoo — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoLP1G7CwYbbCmM3U3"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pyopenms — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoLwjpvwxMrVXihiMB"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pysam — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoJSBV78krSxPQEEmf"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pytdc — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoHb5U3AbLEKXhjABH"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### pyzotero — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoNw3i9tgJHYEBdN3u"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### qiime2-amplicon — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoLyUXVWUpaqWAsUd9"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### qiskit — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoPPLaVnKpr2eevRZY"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### qutip — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoNxnHrQXZ89bd5KfT"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### rdkit — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoN7SJNa5saNos1Pgy"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### relion — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoP2WHxCzn9xRGGAAF"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### relsa-severity-assessment — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoQjhQB5k5Q4UXHwxy"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### research-grants — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoSgmsLU8Timn3Znni"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### rowan — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoQkSW1hnACaiynTf7"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### scanpy — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoWbv8iNoZSaV8cvW9"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### scholar-evaluation — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoVgbkSQsNnrBkB7ko"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### scientific-brainstorming — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoSXbLtDod6zbJ16NM"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### scientific-critical-thinking — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoSNv1SHPX7CHVQTsb"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### scientific-visualization — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoamwHUqDtEcUnp33g"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### scientific-writing — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoeCpWLaS5u7sMwr6c"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### scikit-bio — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoVUSy4CrGLWh9JoDd"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### scikit-learn — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoY8CScpgHK6MWT6PJ"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### scikit-survival — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoYggMNx3oPXx46QiY"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### scvelo — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoYndkP5L3H6ou9UFD"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### scvi-tools — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcobg1nM8V2AN94Tmje"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### seaborn — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcob5YfqLjTdvv7hUKw"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### shap — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcocgHaoeRkwSfgANBi"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### simpy — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoeWAxG2hmt4m5SECd"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### stable-baselines3 — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoctSMD2EGnPcgefz6"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### statistical-analysis — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoe8r9mL6LMSegqSWx"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### statistical-power — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoeSTCGEnT5kfMZbYi"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### statsmodels — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoepH1HaoF6pmmNdxd"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### sympy — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcof983V5N7jrJrZrKy"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### tamarind — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoezSgdr1VXidSMgNi"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### tellurium — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcof1w8RuWNkyGSTF6k"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### tiledbvcf — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcof88PunruQmnbuLni"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### timesfm-forecasting — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcogMo2pmfambsemKpq"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### treatment-plans — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcom54qsHmCkELv1DjD"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### umap-learn — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcogR23QyMtJLCHv51U"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### uncertainty-and-units — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcokTrRjEeR1z9za1Kr"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### usfiscaldata — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcoh9fv2HRbboRKa5pF"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### vaex — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcokutaWgF3QdZ8RPBa"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### venue-templates — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEconEGJDk2YE95aS4oT"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### what-if-oracle — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcok8GHfq4d12ZSrpxm"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.

### zarr-python — ⚪ INFO

- **⚪ INFO** `LLM_ANALYSIS_FAILED` — LLM analysis failed
  > The LLM analyzer encountered an error and could not complete semantic analysis: litellm.BadRequestError: AnthropicException - {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits."},"request_id":"req_011CiEcom64628WV3d9W5ikJ"}
  > **Remediation:** Check your LLM provider configuration (API key, model name, network connectivity). The scan completed with static analysis only — LLM-based threat detection was not performed.
