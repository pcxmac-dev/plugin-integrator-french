# Licence requirements: plugin-integrator-french

What this repository's licence allows, what the parts that are not ours ask, and what the data it fetches allows.

## This repository's code

The code in this repository is released under the BSD Zero Clause License (**0BSD**); the full text is in
[LICENSE](LICENSE). You may use, copy, modify and distribute it for any purpose, with or without fee, with no
conditions at all: no notice to keep, no credit to give. It comes with no warranty.

The copyright holder (the Liminal authors, pcxmac-dev) may release future versions under a stricter licence. Every
version already released stays 0BSD for good. Outside contributions are accepted only under 0BSD terms that keep that
freedom: a contribution is licensed under 0BSD, and may be released later under a stricter licence with the rest.

## Third-party parts in this repository

- `tests/test_french.py`: a few 1926-1927 rows of the Fama/French factors and the line "Copyright 2026 Kenneth R. French", in the library's file format, as a test fixture. Their source is the Kenneth R. French Data Library, which grants no licence. A handful of numbers is too little to carry a licence duty; made-up rows would remove the question.

## Dependencies (installed, not included)

Declared in `pyproject.toml`: only `liminal-libs`, and `pytest` for the tests.

- `liminal-libs` (>= 1.49.0): Liminal's own library, 0BSD under the same decision (D21); its own LICENSE.md lists what it brings in (pandas, numpy, requests and others).
- `pytest` (>= 8, MIT): the `dev` extra, for the tests only.
- The CI workflow (`.github/workflows/ci.yml`) uses GitHub's `actions/checkout@v4` and `actions/setup-python@v5`: build-time only, never shipped; their licence is UNKNOWN (to check).

The packages above are notice-only (MIT, BSD, Apache-2.0): whoever redistributes them keeps their licence and copyright notices. Nothing here ships any of them; pip installs them.

## Software and services it drives

The plugin starts and links no program: it only sends HTTPS requests, through `liminal-libs`' clients. The services below are run by their providers. Liminal ships nothing of theirs and passes on no right in their data: the user runs the downloads.

- The Kenneth R. French Data Library, `https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/`, zipped CSV files, no key: [the library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) states no licence.

## Data terms

What the provider allows, as this repository states it; points marked "to confirm" come from general knowledge of the provider and are to be checked against its current terms and the user's own plan or agreement. These terms bind whoever fetches and uses the data, not this code: the code is 0BSD.

### Kenneth R. French Data Library: the Fama/French 3 and 5 factors, the 49 industry portfolios

Terms: no licence is stated. Every file ends "Copyright <year> Eugene F. Fama and Kenneth R. French" (all rights reserved by default) and is built from the CRSP database (proprietary).

Stated in this repository: the library's files are free to download for research; cite the library (README.md, `__init__.py`).

- **Personal use:** yes, for research, citing the library.
- **Commercial use:** not granted (to confirm).
- **Redistribution:** no: no permission is stated.
- **Attribution:** required: cite the library and keep its copyright line.

The RF column (the 1-month T-bill rate) is third-party data inside those files: from Ibbotson Associates up to 2024-05 and from the ICE BofA US 1-Month Treasury Bill Index from 2024-06. ICE's terms are UNKNOWN (to check); do not republish that series.

For Liminal: store it and show it only to the person whose account or key fetched it; never to another Liminal user, a shared or hosted instance, an export, a public repository or anything commercial.

Liminal's master licence summary: https://github.com/pcxmac-dev/liminal/blob/main/LICENSES.md
