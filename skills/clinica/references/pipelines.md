# Pipelines

## External software

| Pipeline | Needs |
|---|---|
| `t1-linear`, `flair-linear` | ANTs 2.2.0+, or `--use-antspy` |
| `pet-linear` | ANTs 2.2.0+ (no ANTsPy option) |
| `t1-volume`, `pet-volume`, `statistics-volume` | SPM standalone and the MATLAB Runtime |
| `t1-freesurfer`, `statistics-surface` | FreeSurfer 6+ |
| `pet-surface` | FreeSurfer 6+, SPM standalone, PETPVC (its docs page also lists FSL) |
| `dwi-preprocessing-using-t1` | FSL 6.0.1+, ANTs, MRtrix3, Convert3D |
| `dwi-preprocessing-using-phasediff-fmap` | FSL 6.0.1+, ANTs, MRtrix3 |
| `dwi-dti` | FSL, ANTs, MRtrix3 |
| `dwi-connectome` | FreeSurfer, FSL, MRtrix3 |
| `machinelearning-classification` | nothing extra |

`pet-volume` needs PETPVC only for partial volume correction. No MATLAB licence is needed.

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

### Linear: `t1_linear/`, `pet_linear/`

```bash
clinica run t1-linear ./bids ./caps -np 4 --random_seed 42
clinica run t1-linear ./bids ./caps -np 4 --use-antspy
clinica run flair-linear ./bids ./caps -np 4
clinica run pet-linear ./bids ./caps AV45 CEREBELLUM_PONS2 -np 4 --save_pet_in_t1w_space
```

Images are cropped to 169x208x179 at 1 mm unless `-ui` is given. Results vary slightly between runs unless
`--random_seed` is set. The docs describe the ANTsPy option as not extensively tested.

### Volume: `t1/spm/`

```bash
clinica run t1-volume ./bids ./caps ADCN -np 4
clinica run pet-volume ./bids ./caps ADCN FDG PONS -np 4
```

`ADCN` is a group label you choose (letters and digits only). It names the DARTEL template built from these subjects,
which needs at least two images. Reuse the same label in `pet-volume`. To process new subjects with an existing template,
use `t1-volume-existing-template`. Regional values are in `t1/spm/dartel/group-ADCN/atlas_statistics/*.tsv`.

For partial volume correction, pass `-psf psf.tsv` with columns `participant_id`, `session_id`, `acq_label`, `psf_x`,
`psf_y`, `psf_z` (mm). Get these from the scanner information. Do not guess them.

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

The DWI JSON files must contain `PhaseEncodingDirection` and `TotalReadoutTime`. Use the `phasediff-fmap` version when a
phase-difference fieldmap exists. `dwi-dti` and `dwi-connectome` take only the CAPS folder.

## Group statistics

The table needs `participant_id`, `session_id` and one column per variable:

```text
participant_id	session_id	sex	group	age
sub-CLNC0001	ses-M000	Female	CN	71.1
sub-CLNC0002	ses-M000	Male	AD	81.3
```

```bash
clinica run statistics-surface ./caps ADvsCN t1-freesurfer group_comparison covariates.tsv group -c age -c sex -np 4
clinica run statistics-surface ./caps ADvsCN pet-surface group_comparison covariates.tsv group -acq FDG -suvr PONS -np 4
clinica run statistics-volume ./caps ADvsCN t1-volume covariates.tsv group -dartel ADCN -np 4
```

- Results are in `caps/groups/group-ADvsCN/`. In file names, `AD-lt-CN` tests whether AD is **lower than** CN. Both
  directions are saved.
- `statistics-volume` does not correct for multiple comparisons. Read the thresholds from its SPM report, then run
  `statistics-volume-correction`. Do not present uncorrected maps as findings.
- Use one session per person: repeated visits are not independent.

## Machine learning

```bash
clinica run machinelearning-classification ./caps ADCN RegionBased T1w DualSVM RepeatedHoldOut subjects.tsv diagnoses.tsv ./ml -atlas AAL2 -np 4
```

`subjects.tsv` has `participant_id` and `session_id`. `diagnoses.tsv` has `participant_id` and `diagnosis`, with two
labels. For PET, add `-acq` and `-suvr`. If the DARTEL template was built from test subjects as well, information can leak
into the evaluation: report this or build the template from training subjects only.

## Commands to avoid

`deeplearning-prepare-data` is deprecated. The docs say `merge-tsv`, `create-subjects-visits` and
`check-missing-modalities` will move to the separate `clinicaio` library in a later release. They still work in 0.12.0.
