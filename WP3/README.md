# BERN-EASY – Test Data and Seeded Errors (WP3: T3.1–T3.3)

Sample GNSS data collected by hand for developing and testing the data preparation (B4) and validation (B5) modules, plus a set of 20 "seeded errors" with expected results and a draft rule catalogue.

**Author:** Maryam Zamani (WP3) · **Status:** draft v0.2, 7 Dec 2026

## What is in this repository

```text
rinex/                  original downloads (.crx.gz), never edited
  RINEX057/
  RINEX060/
products/               CODE products, one folder per day of year
  057/
  060/
scripts/
  make_errors.sh        creates seeded errors E01-E10
  make_errors_2.sh      creates seeded errors E11-E20
seeded_errors/
  GROUND_TRUTH.xlsx      expected finding and severity of E01-E20
rule_catalogue.xlsx      draft rule catalogue (25 rules)
README.md
.gitignore              excludes rinex_unpacked/ (re-created locally)

rinex_unpacked/         decompressed RINEX 3.04 (.rnx)
  RINEX057/
  RINEX060/
  seeded_errors/        folders E01..E20
```

## 1. Days selected

| DOY | Date        |
|-----|-------------|
| 057 | 26 Feb 2026 |
| 060 | 01 Mar 2026 |

## 2. Observation data (RINEX)

- **Source:** BKG IGS data centre, <https://igs.bkg.bund.de/root_ftp/IGS/obs/>
- **Path:** `/root_ftp/IGS/obs/2026/<DOY>/` (DOY = day of year)
- Downloaded manually with the browser (no registration needed).
- **Format:** RINEX 3, long file names, 30 s sampling, Hatanaka-compressed and gzipped (`*_30S_MO.crx.gz`).
- **Stations (4 per day):** MEDI00ITA (Medicina, Italy), NRC100CAN (Ottawa, Canada), POHN00FSM (Pohnpei, Micronesia), WILL00CAN (Williams Lake, Canada).

## 3. Satellite products (CODE final)

- **Source:** CODE / AIUB (University of Bern), <https://www.aiub.unibe.ch/download/CODE/> (directory listing, folder 2026)
- **Series:** CODE final (`COD0OPSFIN`). Downloaded manually, 4 files per day:

| Type  | Name pattern                                   | Content                    |
|-------|------------------------------------------------|----------------------------|
| Orbit | `COD0OPSFIN_<YYYYDDD>0000_01D_05M_ORB.SP3.gz`  | Precise orbits, 5 min      |
| Clock | `COD0OPSFIN_<YYYYDDD>0000_01D_30S_CLK.CLK.gz`  | Satellite clocks, 30 s     |
| ERP   | `COD0OPSFIN_<YYYYDDD>0000_01D_01D_ERP.ERP.gz`  | Earth rotation parameters  |
| Bias  | `COD0OPSFIN_<YYYYDDD>0000_01D_01D_OSB.BIA.gz`  | Observable-specific biases |

- Not downloaded on purpose: SNX solutions, GIM/ION, TRO, ATT.OBX, 05S clocks.
- Files keep the exact names published by the data centres.

## 4. Decompression

- `.crx.gz` files were decompressed with the Python package [`hatanaka`](https://pypi.org/project/hatanaka/) (gzip + Hatanaka in one step), giving RINEX 3.04 (`.rnx`) files. The originals in `rinex/` are kept untouched.
- **Check:** header of MEDI00ITA (DOY 057) shows RINEX 3.04, MIXED (GPS, GLONASS, Galileo) and INTERVAL 30.000.
- Product files (`.gz`) are left compressed.

## 5. Seeded errors (test set for the QC rules)

Created with `make_errors.sh` (E01–E10, from MEDI00ITA, DOY 057) and `make_errors_2.sh` (E11–E20, from NRC100CAN, DOY 060). Each case sits in its own folder `rinex_unpacked/seeded_errors/Exx/`. The expected finding and severity of each case are in `seeded_errors/GROUND_TRUTH.xlsx`.

| ID  | Error                                              | Severity |
|-----|----------------------------------------------------|----------|
| E01 | RINEX file truncated                               | blocking |
| E02 | Corrupted .gz archive                              | blocking |
| E03 | Empty file                                         | blocking |
| E04 | Date in file name differs from data                | blocking |
| E05 | RINEX 2 style name with RINEX 3 content            | warning  |
| E06 | Header INTERVAL (1 s) differs from data (30 s)     | warning  |
| E07 | Requested station missing                          | blocking |
| E08 | Header marker name differs from file name          | warning  |
| E09 | 3-hour data gap (06:00–09:00)                      | warning  |
| E10 | Clock product of another day (057 used for 060)    | blocking |
| E11 | Unsupported RINEX version in header                | blocking |
| E12 | END OF HEADER line missing                         | blocking |
| E13 | Duplicate file for same station and day            | warning  |
| E14 | APPROX POSITION XYZ = 0 0 0                        | info     |
| E15 | Unknown antenna type                               | warning  |
| E16 | Windows line endings (CRLF)                        | warning  |
| E17 | Only 12 h of data instead of 24 h                  | warning  |
| E18 | Header only, no observation epochs                 | blocking |
| E19 | Truncated orbit (SP3) product                      | blocking |
| E20 | ERP product missing                                | blocking |

Total: 20 seeded errors (KPI minimum: 20; more can be added later).

Severity levels:

- **blocking** = stops the run
- **warning** = shown, user can continue
- **info** = informational only

## 6. Rule catalogue (T3.3, draft v0.2)

`rule_catalogue.xlsx`: one rule per row (ID, severity, what is checked, action for the user, source, source status, which seeded error tests it).

25 rules. 20 rules are tested by the seeded errors E01–E20 (see the `tested_by` column). 5 rules have no seeded error yet: R011 and R022–R025 (the last four were added from the sources).

Source check (RINEX 3.04 specification + Bernese 5.4 tutorial), rules R001–R021:

- **FOUND:** 12 rules (R004, R005, R008, R010–R016, R018, R021)
- **PARTIAL:** 7 rules (R001–R003, R007, R009, R019, R020)
- **NOT FOUND:** 2 rules (R006, R017) – own rules, to be confirmed by the tutors

Notes:

- R015 is "info": RINEX allows a zero position when unknown (s6.6) and Bernese takes coordinates from its own CRD files.
- Missing bias files are a warning (R022): Bernese can use default CODE biases (tutorial s3.4). Missing orbit/ERP/clock is blocking (R021).
- The 10 min gap threshold (R009) is a project choice, to be confirmed.
- The full Bernese 5.4 user manual was not available; the Bernese references are to the tutorial "Terminal Session". To be completed with user-manual page numbers.

## 7. How to reproduce

Needs Python 3 with the package `hatanaka`:

```bash
pip3 install hatanaka
```

Run everything from the **root of the repository**.

**1. Copy the originals:**

```bash
cp -R rinex rinex_unpacked
```

**2. Decompress them** (the `.crx.gz` files stay, the `.rnx` files are added):

```bash
cd rinex_unpacked
python3 -c "import hatanaka, glob; [hatanaka.decompress_on_disk(f) for f in sorted(glob.glob('**/*.crx.gz', recursive=True))]"
```

**3. Create the seeded errors.** Stay inside `rinex_unpacked/` and run each script once (`products/` must be next to `rinex_unpacked/`):

```bash
bash ../scripts/make_errors.sh
bash ../scripts/make_errors_2.sh
```

**4. Check:** `rinex_unpacked/seeded_errors/` contains E01..E20 and its `GROUND_TRUTH.xlsx` has 21 lines (header + 20 errors). The file `seeded_errors/GROUND_TRUTH.xlsx` in the repository is the reference.

> **Note:** the scripts use paths relative to `rinex_unpacked/`, so run them from there. Do not run a script twice (it writes/appends to `GROUND_TRUTH.xlsx`).

## 8. Status and next steps

- [x] T3.1 sample data downloaded (2 days, 4 stations)
- [x] T3.2 manual decompression done (automation is B4's job)
- [x] Seeded error set E01–E20 with ground truth
- [x] Rule catalogue v0.2 with sources (RINEX 3.04, Bernese tutorial)
- [ ] Hand over test set and catalogue to Ji for T3.4 (automated QC)

## 9. References

- RINEX 3.04 specification (IGS/RTCM, 23 Nov 2018): <https://files.igs.org/pub/data/format/rinex304.pdf>
- Bernese GNSS Software 5.4, Tutorial "Terminal Session" (AIUB): <https://www.bernese.unibe.ch/docs/TERMINAL.pdf>
- Bernese 5.4 RINEX tools (EUREF 2022 slides): <https://bernese.aiub.unibe.ch/features/docs/RD_EUREF2022_beamer.pdf>
- CODE products and AIUB download area: <https://www.aiub.unibe.ch/download/CODE/>

---

*Data are public and used for testing only.*
