# OULAD source files used for the reported run

The dataset is not redistributed here. `src/collect/download_oulad.sh` fetches it from the UCI Machine Learning Repository (doi: 10.24432/C5KK69, CC BY 4.0). The SHA-256 hashes below identify the files used for every result in this repository.

| file | bytes | sha256 |
|---|---|---|
| assessments.csv | 8,211 | 9ce92381e4a0ac457f8e251b2eb2c179ed51e023ab30d1d671a0268bd62316ba |
| courses.csv | 526 | 4f16eee7454b15e109b0a21a0e43be820e6846ed6f9301bb7feb5ab5ad737a75 |
| studentAssessment.csv | 5,690,483 | b1839e17618a5de36b6d189a242d3123f7939a56c8c9ccef0c17b9199c614a6b |
| studentInfo.csv | 3,462,763 | 815fbc3e2de29f79900bc63f0345a35db62c9146afaa1d86e7107b8b3beffc60 |
| studentRegistration.csv | 1,132,550 | bbc87a0de1fe2a9ec6decce1ca6c1a02cf17b54ad3bdcc673fc6413b41c61d47 |
| studentVle.csv | 453,836,331 | 52668253d876c5becbcb72185977152700cecab2942aca807fecc3dd54b937f0 |
| vle.csv | 270,612 | d7a146497edd0e47ef536144b58796c07b554002d3753e848b8e4cd8a56f4c38 |

## Record of access

These are local records and cannot be verified independently.

- Analysis plan and configuration deposited on OSF (osf.io/8bn3j): 15 June 2026, 11:14 UTC (server timestamp of the files).
- OULAD downloaded to the author's computer: 15 June 2026; the download folder was last changed at 11:56 UTC.
- First run of the pipeline on the data: 15 June 2026, 12:21 UTC (timestamp written by `load_oulad.py`; recorded in `environment.txt`).
- The manifest written on 15 June was overwritten when the pipeline was re-run on 7 September 2026 (build v2). The files themselves were not changed; their modification times are those of the original archive (2015).
- The two files in `prereg/` are byte-identical to the files on OSF, which are at version 1 (created 2026-06-15T11:14:47Z and 11:14:55Z; SHA-256 e1f900d1… and e4e5e067…; checked through the public OSF API on 26 December 2026).
