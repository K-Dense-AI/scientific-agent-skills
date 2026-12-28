---
name: clinica
description: Runs Clinica, the command-line platform for clinical neuroimaging studies of Alzheimer's disease and other dementias. Use to convert ADNI, AIBL, OASIS, NIFD, GENFI, HABS, IXI or UK Biobank downloads to BIDS, to process T1w MRI, FLAIR, PET (FDG, amyloid, tau) or diffusion MRI into a CAPS dataset, to run group statistics or machine learning on the results, or to diagnose a failing `clinica` command.
license: MIT
compatibility: Linux or macOS, Python 3.10 to 3.13. Most pipelines also need external software such as ANTs, FreeSurfer, FSL, MRtrix3 or SPM standalone.
metadata:
  version: "1.0"
  skill-author: noel1155
---

# Clinica

Clinica reads a **BIDS** dataset (raw, organised scans) and writes a **CAPS** dataset (processed results).
Targets Clinica 0.12.0. If the installed version differs, trust `clinica <group> <command> -h` over this file.
Faults marked 0.12.0 may be fixed in later releases: check the release notes or try one session.
Command syntax was checked against that release. Only `t1-linear` (with ANTsPy) and voxel-based classification were run,
both on synthetic images; the rest was checked against the source code and docs. Treat paths, labels and file names in the examples as illustrative.

## When to use

- Turning a downloaded dementia study into BIDS.
- Processing T1w, FLAIR, PET or diffusion scans of many subjects with one consistent tool.
- Comparing groups or classifying diagnoses from Clinica outputs.
- Working out why a `clinica` command was rejected, stopped or skipped sessions.

For general BIDS organisation, validation or DICOM conversion outside the supported studies, use the `bids` skill instead.

## Rules that prevent most failures

1. **Use the names printed by `-h` for tracers and regions.** The online docs show `18FFDG` and `pons`.
   With click 8.2 or later, which current installs use, the CLI rejects those and accepts only the names below.

   | Meaning | Type this | Appears in file names as |
   |---|---|---|
   | FDG | `FDG` | `18FFDG` |
   | Amyloid | `AV45`, `FBB`, `FMM`, `PIB` | `18FAV45`, `18FFBB`, `18FFMM`, `11CPIB` |
   | Tau | `AV1451` | `18FAV1451` |
   | Regions usual for FDG | `PONS`, `PONS2` | `pons`, `pons2` |
   | Regions usual for amyloid | `CEREBELLUM_PONS`, `CEREBELLUM_PONS2` | `cerebellumPons`, `cerebellumPons2` |

   If these are rejected, use the right-hand column: an older click is installed, or a later Clinica release has restored
   the documented names (https://github.com/aramis-lab/clinica/issues/1772). Values are case-sensitive.
   The same applies to `-rec` (such as `CO_REGISTERED_AVERAGED`) and `-atlas` (`AAL2`, `AICHA`, `HAMMERS`, `LPBA40`,
   `NEUROMORPHOMETRICS`). Inside a PSF table, always use the file-name form (`18FFDG`).
2. **Set `-np` to limit CPU and memory use.** The default is all CPUs but one. Values above the CPU count are rejected.
3. **Every subject needs a session folder** (`sub-X/ses-M000/...`). Without one, Clinica asks to create a copy named
   `<bids>_clinica_compliant`. Tell the user before accepting: it uses extra disk space.
4. **Pass `-wd <dir>` for long runs.** After a crash, repeat the same command with the same directory to resume.
5. **Never answer a prompt blindly** (for example with `yes |`). Clinica also asks when disk space is short and before
   deleting files in a non-empty `center-nifti` output folder.
6. **Start with one or two sessions** using `-tsv`, inspect the output, then run everyone.
7. **Some faults in 0.12.0 give wrong results without an error.** The most serious: `oasis3-to-bids` can write another
   person's clinical scores, so do not use them (see [references/converters.md](references/converters.md)).
   `machinelearning-classification` pairs diagnoses with people by row order, not by ID, so keep both tables in the same
   order, and do not report its `DualSVM` `auc` (see [references/pipelines.md](references/pipelines.md)).

## Workflow

### 1. Install and check

```bash
pip install clinica
clinica --version
```

Then install only the software the chosen pipeline needs: see [references/pipelines.md](references/pipelines.md).

### 2. Get a BIDS dataset

Already BIDS: go to step 3. A supported public study: see [references/converters.md](references/converters.md).
Other DICOM data: use a general BIDS converter, since Clinica only converts specific studies.

```bash
clinica convert adni-to-bids ./ADNI ./ADNI_clinical ./bids -m T1 -m PET_FDG -np 4
```

### 3. Inspect it

```bash
clinica iotools describe ./bids
clinica iotools check-missing-modalities ./bids ./reports
```

In 0.12.0, `check-missing-modalities` needs a `sub-X/sub-X_sessions.tsv` file for every subject and fails on
session names that are not `ses-M` plus a number, such as `ses-01` or OASIS-2's `ses-MR1`. If it stops there, the `missing_mods_ses-*.tsv` tables are already written and usable.

SPM-based pipelines can fail or give blank images when the image origin is far from the centre. If Clinica warns about this:

```bash
clinica iotools center-nifti ./bids ./bids_centered -m T1w -m pet
```

### 4. Pick a pipeline

| Goal | Run, in order |
|---|---|
| T1w scans aligned to MNI, e.g. for deep learning | `t1-linear` |
| PET aligned to MNI, scaled to a reference region (SUVR) | `t1-linear`, `pet-linear` |
| Grey matter maps and regional values | `t1-volume` |
| Regional or voxel PET values | `t1-volume`, `pet-volume` |
| Cortical thickness and subcortical volumes | `t1-freesurfer` |
| PET on the cortical surface | `t1-freesurfer`, `pet-surface` |
| Diffusion maps (FA, MD) | `dwi-preprocessing-using-t1` or `dwi-preprocessing-using-phasediff-fmap`, then `dwi-dti` |
| Structural connectome | `t1-freesurfer` and DWI preprocessing, then `dwi-connectome` |
| Compare groups | `t1-volume` or `pet-volume`, then `statistics-volume` (`statistics-surface` fails in 0.12.0) |
| Classify, e.g. AD vs CN | `t1-volume` or `pet-volume`, then `machinelearning-classification` with `VoxelBased` |

### 5. Run on a small subset, then on everyone

`subset.tsv` is tab-separated:

```text
participant_id	session_id
sub-CLNC0001	ses-M000
```

```bash
clinica run t1-linear ./bids ./caps -tsv subset.tsv -np 4 -wd ./work
clinica run pet-linear ./bids ./caps FDG PONS -tsv subset.tsv -np 4 -wd ./work
```

`t1-freesurfer` takes about 10 to 15 hours per scan, so agree the scope with the user first.

### 6. Check the results

A command can finish without an error after skipping sessions, so read its messages and check the outputs:

```bash
clinica iotools check-missing-processing ./bids ./caps ./processing.tsv
```

`1` means an output folder or file exists, not that it is good. Diffusion is not covered. **In 0.12.0 the `t1-linear`
column is always `0`**, because the check looks for a folder named `t1-linear` while the pipeline writes `t1_linear`.
For that pipeline, look for images in `caps/subjects/*/ses-*/t1_linear/` instead, and do not rerun on the strength of
the `0`. Two more limits in 0.12.0:

- Sessions with no output at all are missing from the table, not shown as `0`. Compare it with the BIDS session list.
- It crashes with a `TypeError` once `pet-volume` results exist. List the output files instead.

Look at images before running statistics.

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| `'18FFDG' is not one of 'PIB', ...` | Rule 1: use `FDG`. |
| The command appears to hang | It is waiting at a prompt. See rules 3 and 5. |
| "already processed ... will be ignored" | Output exists in the CAPS folder, so those sessions are skipped. Use a new CAPS folder to redo them. |
| `flair-linear` skips every session | It mistakes `t1-linear` outputs for its own. Give it a separate CAPS folder. |
| `RegionBased` classification: `..._statistics.tsv doesn't exists` | File-name fault in 0.12.0: use `VoxelBased`. |
| "DARTEL template ... already exists" | Choose a new group label. For new subjects on an existing template, use `t1-volume-existing-template`. |
| "no image was found to run the pipeline" | Check the BIDS names, the `-tsv` contents, the tracer and `-rec`. |
| More than one PET image matches | Several reconstructions exist: choose one with `-rec`. |
| Missing software or environment variable | See [references/pipelines.md](references/pipelines.md). |
| Blank or failed SPM segmentation | Centre the images (step 3). |
| PETPVC "Failed to allocate memory" | Rerun with the same `-wd` and a lower `-np`. |
| `gtmseg` fails in `pet-surface` on macOS | Known problem with long CAPS paths: use a short one. |
| `crash-*.pklz` file | Read it with `nipypecli crash <file>`. Open only files from your own runs. |

Logs go to the current folder unless `CLINICA_LOGGING_DIR` is set.

## Working with patient data

- These studies have data use agreements. Do not upload scans, clinical tables or identifiers to other services.
- Prefer counts and summaries over printing participant rows.
- Outputs are for research, not diagnosis. Report exclusions and failed sessions with any result.

## References

- [references/converters.md](references/converters.md): inputs and options for each study.
- [references/pipelines.md](references/pipelines.md): software, commands, outputs, statistics and machine learning.
- Documentation: https://aramislab.paris.inria.fr/clinica/docs/public/latest/
- To cite: Routier et al., 2021, https://doi.org/10.3389/fninf.2021.689675, plus the papers on each pipeline's page.
