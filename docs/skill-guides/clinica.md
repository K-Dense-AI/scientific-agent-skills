[All skill guides](README.md) / Clinica

# Clinica

**Take a dementia imaging study from download to processed scans and group comparisons with one documented tool.**

Clinica is an open-source command-line platform for clinical neuroimaging studies. It converts public studies such as ADNI, AIBL and OASIS to the BIDS layout, then runs established tools (ANTs, SPM, FreeSurfer, FSL and MRtrix3) and stores the results in a consistent structure called CAPS.

This skill helps choose a pipeline, write a command the installed version accepts, start with a small subset, and find out why a run stopped.

## Questions this skill can help you explore

- **Which scans does this study really contain?** Count the available modalities per visit before processing.
- **Which pipeline fits the question?** Choose between linear, volume, surface and diffusion processing.
- **Do two groups differ?** Compare grey matter or PET uptake, with covariates.

## What you bring

Provide a study you are authorised to use, with its images and clinical tables, or an existing BIDS dataset. Install the external software for the chosen pipeline. Surface PET processing also needs the scanner's point spread function.

## How it works

1. **Convert.** Turn a supported study into BIDS, limited to the modalities needed.
2. **Inspect.** Check which modalities are missing and whether images need centring.
3. **Try a subset.** Run one or two sessions and look at the output.
4. **Process everyone.** Use a working directory so an interrupted run can resume.
5. **Check and analyse.** Confirm that outputs exist, review images, then run statistics or classification.

## What you get

| Output | What it helps you do |
| --- | --- |
| BIDS dataset | Keep raw scans and clinical data in a standard layout. |
| CAPS dataset | Find processed images and regional measures for each session. |
| Missing-data tables | Report which sessions lack a modality or an output. |
| Group maps or classifier results | Examine differences between diagnostic groups. |

## Example request

> Use the Clinica skill to convert the T1 and FDG PET scans in my ADNI download to BIDS. Tell me how many sessions have both, run the linear T1 and PET pipelines on two sessions, and show me the outputs before processing the rest.

*This is an illustrative research request, not a reported result.*

## Interpreting the results

**An output file existing does not mean the processing worked.** Review images for registration and segmentation errors. The volume statistics pipeline produces uncorrected maps first; correct for multiple comparisons before reporting. Results are for research, not diagnosis.

The skill does not provide study access, and ADNI 4 is not supported by the converter. Its command syntax was checked against Clinica 0.12.0. Only the linear T1 pipeline and voxel-based classification were run, both on synthetic images; nothing was run on real scans. The skill also points out known faults in Clinica 0.12.0: surface-based group statistics do not work, and the OASIS-3 converter can assign one person's clinical scores to another.

## Get started

Clinica 0.12.0 runs on Linux and macOS with Python 3.10 to 3.13. External software depends on the pipeline. Studies have their own data use agreements, so keep scans and participant tables on approved systems.

[Setup and technical instructions](../../skills/clinica/SKILL.md)
