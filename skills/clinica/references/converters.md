# Converters

The user must already have access to the study and have downloaded it. Clinica does not download data.

| Command | Study | Converts | Needs dcm2niix |
|---|---|---|---|
| `adni-to-bids` | ADNI 1, GO, 2, 3 | see `-m` below | yes |
| `aibl-to-bids` | AIBL | T1; PET: PiB, AV45, flutemetamol | yes |
| `genfi-to-bids` | GENFI Data Freeze 6 and 7 only | T1, T2, DWI, fieldmaps, resting fMRI | yes |
| `nifd-to-bids` | NIFD | T1, FLAIR; PET: FDG, PiB | yes |
| `ukb-to-bids` | UK Biobank | T1, T2 FLAIR, DWI, SWI, resting and task fMRI | yes |
| `habs-to-bids` | HABS | T1, FLAIR, PET | no |
| `ixi-to-bids` | IXI | T1, T2, PD, angiography, DTI | no |
| `oasis-to-bids` | OASIS-1 | T1 | no |
| `oasis2-to-bids` | OASIS-2 | T1 | no |
| `oasis3-to-bids` | OASIS-3 | T1, T2star, FLAIR, DWI, fMRI, PET | no |

dcm2niix must be version 1.0.20230411 or later.

**Argument order differs.** Most take images, clinical data, then the output folder. The exceptions:

| Command | Arguments |
|---|---|
| `genfi-to-bids` | images, output (clinical data is optional, with `-cdd`) |
| `habs-to-bids` | downloads, output (leave the downloaded archives zipped) |
| `ixi-to-bids` | images, **output, clinical data** |

For OASIS-3, download the scans in both BIDS and NIFTI formats, and pass the `OASIS3_data_files` folder as clinical data.
Check the options with `-h` first:

```bash
clinica convert oasis3-to-bids -h
```

## ADNI

```bash
clinica convert adni-to-bids ./ADNI ./ADNI_clinical ./bids -m T1 -np 4
```

- `./ADNI` holds the images as downloaded. `./ADNI_clinical` holds the CSV files from "Study Data". Do not rename either.
- `-m` takes `T1`, `PET_FDG`, `PET_AMYLOID`, `PET_TAU`, `DWI`, `FLAIR`, `FMRI` or `FMAP`. Repeat it for several.
- `-sl subjects.txt` limits the run. One ID per line, in ADNI form (`001_S_0001`).
- `-c` converts only the clinical data.
- `-f` forces a new extraction.
- **ADNI 4 is not supported.** The Clinica docs also warn that the converter does not match the download interface
  introduced in late 2024, and recommend clinical files downloaded before September 2024.
- When several scans exist for a visit, one is chosen using ADNI's quality tables; scans that failed quality control are
  dropped. Fewer converted scans than downloaded ones is therefore expected.

## After converting

```bash
clinica iotools describe ./bids
clinica iotools check-missing-modalities ./bids ./reports
```

Compare the counts with the download before processing.
