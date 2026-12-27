# Converters

The user must already have access to the study and have downloaded it. Clinica does not download data.

| Command | Study | Needs dcm2niix |
|---|---|---|
| `adni-to-bids` | ADNI 1, GO, 2, 3 | yes |
| `aibl-to-bids` | AIBL | yes |
| `genfi-to-bids` | GENFI | yes |
| `nifd-to-bids` | NIFD | yes |
| `ukb-to-bids` | UK Biobank | yes |
| `habs-to-bids` | HABS | no |
| `ixi-to-bids` | IXI | no |
| `oasis-to-bids`, `oasis2-to-bids`, `oasis3-to-bids` | OASIS 1, 2, 3 | no |

dcm2niix must be version 1.0.20230411 or later. Arguments and options differ per study, so run `-h` first:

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
