# Pipelines

## External software

| Pipeline | Needs |
|---|---|
| `t1-linear`, `flair-linear` | ANTs 2.2.0+, or `--use-antspy` |
| `pet-linear` | ANTs 2.2.0+ (no ANTsPy option) |
| `t1-volume`, `pet-volume`, `statistics-volume` | SPM standalone and the MATLAB Runtime |
| `t1-freesurfer` | FreeSurfer 6+ |
| `pet-surface` | FreeSurfer 6+, SPM standalone, PETPVC (its docs page also lists FSL) |
| `dwi-preprocessing-using-t1` | FSL 6.0.1+, ANTs, MRtrix3, Convert3D |
| `dwi-preprocessing-using-phasediff-fmap` | FSL 6.0.1+, ANTs, MRtrix3 |
| `dwi-dti` | FSL, ANTs, MRtrix3 |
| `dwi-connectome` | FreeSurfer, FSL, MRtrix3 |
| `machinelearning-classification` | nothing extra |

`pet-volume` needs PETPVC only for partial volume correction. SPM standalone must be version 25 or later, with the MATLAB
Runtime it was built for. No MATLAB licence is needed.

| Software | Environment variables |
|---|---|
| ANTs before 2.5.0 | `ANTSPATH` |
| FreeSurfer | `FREESURFER_HOME`, then source `SetUpFreeSurfer.sh` |
| FSL | `FSLDIR`, then source `etc/fslconf/fsl.sh` |
| SPM standalone | `SPMSTANDALONE_HOME` (folder with `run_spm*.sh`) and `MCR_HOME` |

Ask before editing the user's shell configuration.

## Common options

| Option | Meaning |
|---|---|
| `-tsv FILE` | Only these `participant_id` / `session_id` rows |
| `-wd DIR` | Keep intermediate files, so a crashed run can resume |
| `-np N` | Number of parallel processes |

## Commands and outputs

Subject outputs are under `caps/subjects/<sub>/<ses>/`.

### Linear: `t1_linear/`, `flair_linear/`, `pet_linear/`

```bash
clinica run t1-linear ./bids ./caps -np 4 --random_seed 42
clinica run t1-linear ./bids ./caps -np 4 --use-antspy
clinica run flair-linear ./bids ./caps_flair -np 4
clinica run pet-linear ./bids ./caps AV45 CEREBELLUM_PONS2 -np 4 --save_pet_in_t1w_space
```

Images are cropped to 169x208x179 at 1 mm unless `-ui` is given. Results vary slightly between runs unless
`--random_seed` is set (the docs ask for ANTs 2.3.0+ for this). The docs describe the ANTsPy option as not extensively
tested.

**Give `flair-linear` its own CAPS folder.** In 0.12.0 it looks for `t1-linear` outputs to decide what is already done, so
in a shared folder it skips those sessions and still ends normally. If both outputs do end up in one folder, `pet-linear`
finds two transforms with the same name and fails.

### Volume: `t1/spm/`, `pet/preprocessing/`

```bash
clinica run t1-volume ./bids ./caps ADCN -np 4
clinica run pet-volume ./bids ./caps ADCN FDG PONS -np 4
```

`ADCN` is a group label you choose (letters and digits only). It names the DARTEL template built from these subjects,
which needs at least two images. Reuse the same label in `pet-volume`, but not for a second `t1-volume` run: if the
template exists, `t1-volume` segments the images, then warns and ends normally without running the later steps. To process
new subjects with an existing template, use `t1-volume-existing-template`.

Regional values are in `t1/spm/dartel/group-ADCN/atlas_statistics/*.tsv` and, for PET, in
`pet/preprocessing/group-ADCN/atlas_statistics/*.tsv`. With Python 3.11 or later, these names contain
`space-T1AndPetVolumeAtlasName.AAL2` instead of `space-AAL2`.

For partial volume correction, pass `-psf psf.tsv` with columns `participant_id`, `session_id`, `acq_label`, `psf_x`,
`psf_y`, `psf_z` (mm). `acq_label` must match the file names, so write `18FFDG` even though the command takes `FDG`:

```text
participant_id	session_id	acq_label	psf_x	psf_y	psf_z
sub-CLNC0001	ses-M000	18FFDG	<x>	<y>	<z>
```

Get the values from the scanner information. Do not guess them.

### Surface: `t1/freesurfer_cross_sectional/`, `pet/surface/`

```bash
clinica run t1-freesurfer ./bids ./caps -np 4 -wd ./work
clinica run t1-freesurfer ./bids ./caps --recon_all_args="-bigventricles -qcache" -np 4
clinica run pet-surface ./bids ./caps FDG PONS psf.tsv -np 2 -wd ./work
```

`--recon_all_args` needs the `=`. Here the PSF table is required. For several visits per person, see
`t1-freesurfer-longitudinal` and `pet-surface-longitudinal`.

### Diffusion: `dwi/`

```bash
clinica run dwi-preprocessing-using-t1 ./bids ./caps -np 4 -wd ./work
clinica run dwi-dti ./caps -np 4
clinica run dwi-connectome ./caps -np 4
```

The DWI JSON files must contain `PhaseEncodingDirection` and `TotalReadoutTime` (or `EstimatedTotalReadoutTime`). Use the
`phasediff-fmap` version when a phase-difference fieldmap exists; its JSON must contain `EchoTime1` and `EchoTime2`.
`dwi-dti` and `dwi-connectome` take only the CAPS folder. Outputs are in `preprocessing/`, `dti_based_processing/` and
`connectome_based_processing/`.

## Group statistics

The table needs `participant_id`, `session_id` and one column per variable:

```text
participant_id	session_id	sex	group	age
sub-CLNC0001	ses-M000	Female	CN	71.1
sub-CLNC0002	ses-M000	Male	AD	81.3
```

```bash
clinica run statistics-volume ./caps ADvsCN t1-volume covariates.tsv group -dartel ADCN -np 4
```

- **Do not use `statistics-surface` in 0.12.0.** It stops with an error on any input
  (https://github.com/aramis-lab/clinica/issues/1732), and for PET with Python 3.11 or later it also looks for the wrong
  file names (https://github.com/aramis-lab/clinica/issues/1733). Compare surface data with another tool, or check whether a later
  release fixes it.
- `ADvsCN` labels this analysis; use a new label for each one. `-dartel` takes the label given to `t1-volume`.
- `statistics-volume` needs exactly two values in the contrast column, and an image for every row: a missing one stops it
  with an `IndexError`.
- Results are in `caps/groups/group-ADvsCN/`. In file names, `AD-lt-CN` tests whether AD is **lower than** CN. Both
  directions are saved.
- `statistics-volume` does not correct for multiple comparisons. Read the thresholds from its SPM report, then run
  `statistics-volume-correction`. Do not present uncorrected maps as findings.
- Use one session per person: repeated visits are not independent.

## Machine learning

```bash
clinica run machinelearning-classification ./caps ADCN VoxelBased T1w DualSVM RepeatedHoldOut subjects.tsv diagnoses.tsv ./ml -np 4
```

`subjects.tsv` has only `participant_id` and `session_id`, in that order. `diagnoses.tsv` has `participant_id`
and `diagnosis`, with two labels. **Keep the rows of both files in the same order**: Clinica pairs them by position, not by
ID, so a different order mislabels people without any error. For PET, add `-acq` and `-suvr`.

**Use `VoxelBased`, not `RegionBased`, in 0.12.0.** For T1w, `RegionBased` looks for a shorter file name than the one
`t1-volume` writes, so it stops with "doesn't exists". It was not checked for PET on tables
written by `pet-volume`. To classify on regional values, read the `atlas_statistics` tables with a general machine learning
library.

Use `RepeatedHoldOut`: `RepeatedKFoldCV` crashes in 0.12.0 (https://github.com/aramis-lab/clinica/issues/1735).

Reading the results:

- Labels are sorted alphabetically and the second is the positive class. With `AD` and `CN`, `sensitivity` is the rate for
  CN and `specificity` the rate for AD.
- With `DualSVM`, do not report `auc` as it is: it comes from separately fitted probabilities and can be reversed or stuck
  near 0.5, even with hundreds of people and a good classifier. Use the balanced accuracy.

If the DARTEL template was built from test subjects as well, information can leak
into the evaluation: report this or build the template from training subjects only.

## Commands to avoid

`deeplearning-prepare-data` is deprecated. The docs say `merge-tsv`, `create-subjects-visits` and
`check-missing-modalities` will move to the separate `clinicaio` library in a later release. In 0.12.0 they
still run, with limits: `check-missing-modalities` can stop early (see SKILL.md), and `merge-tsv` with `-caps` stops by
default if the CAPS folder holds `dwi-dti` results or has no `groups/` folder. Naming only other pipelines
with `-p`, such as `-p t1-freesurfer`, avoids this.
