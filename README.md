# Improvement of "Artificial Intelligence, Automation, and the Economy" (Executive Office of the President, 2016)

Report of December 2016. Box 1 (Council of Economic Advisers): 2.2 to 3.1 million US jobs that automated vehicles may threaten or substantially alter.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the
report by the census project, for the chain behind Box 1 and Tables 1 and 2, with tests and planted errors. Everything is in `improved/`.
It holds none of the authors' materials and no input data. The only text taken from the report is a typed table of its printed inputs (the
replacement weights of Table 2 and the 364,000 self-employed drivers), in `improved/inputs/printed_inputs.tsv`.

## Where to get the original materials

- **The report**: Executive Office of the President, "Artificial Intelligence, Automation, and the Economy", December 2016, published on the
  Obama White House archive site. The authors published no code and no data for it. Section 2 of the report lists the places searched.
- **BLS Occupational Employment Statistics, national estimates, May 2015** (public, free, no sign-in):
  https://www.bls.gov/oes/special-requests/oesm15nat.zip, listed on https://www.bls.gov/oes/tables.htm. The site refuses scripted downloads:
  download it in a browser. The copy used has sha256 cd82bfc9f3fa9df41099cd88cc1116eee645f5d5c7878c408e97a6dd12cabb0c.
- **Diagnostics only** (optional): the state tables of May 2015, `oesm15st.zip`, and the national file of May 2016, `national_M2016_dl.xlsx`
  (inside `oesm16nat.zip`), from the same BLS page.

## Running

Python 3 with openpyxl. From `improved/`, with `oesm15nat.zip` in `inputs/bls/`:

    python3 code/run_all.py inputs       # Box 1, Tables 1 and 2: results and checks in out/
    python3 test/test_chain.py inputs    # arithmetic on printed Table 1 and the planted errors

The first command exits with an error when a check on the main file fails.
