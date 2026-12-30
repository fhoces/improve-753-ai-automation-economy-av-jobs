# Improvement report: jobs threatened by automated vehicles (Box 1)

| | |
|---|---|
| Study | Artificial Intelligence, Automation, and the Economy |
| Authors | Executive Office of the President (Council of Economic Advisers estimate in Box 1), 2016 |
| Version used | The report of December 2016, copy marked "embargoed until 4:30 pm ET, December 20, 2016" |
| Census score before | 2 of 6: method described in detail, with one step described briefly: the weights by occupation are printed as ranges and called judgments; no code or data published |
| Census score after | 5 of 6: our code on the public BLS file the report names gives both ends of the range; marks "our code; public BLS data; inputs as printed (the weights and the 364,000 self-employed drivers)" |
| Date | 28 December 2026 (build); 29 December 2026 (run on the BLS file and second check) |
| Done by | Opus (build and a separate second check), under the census project's improvement protocol |
| Cost | 3.26 dollars at API list prices: 1.37 for the searches, the code and its checks and 1.89 for the second check and this repository |

## 1. Summary
The report estimates that automated vehicles may threaten or substantially change 2.2 to 3.1 million US jobs, and publishes no code or data. This improvement writes the chain from the public BLS employment file of May 2015 and the report's printed weights to the two ends of the range, with tests. On that file it gives 2,196,942 to 3,089,990 jobs, the printed 2.2 to 3.1 million, and the employment of each occupation equals Table 1 exactly.

## 2. What the authors published
The report prints the occupations, their BLS codes and employment (Table 1, page 18), the range of replacement weights by occupation and the results (Table 2, page 19). No code, spreadsheet or data file. Searched on 22 December 2026 (report text, the White House post, GitHub, Zenodo, Hugging Face; Harvard Dataverse refused, OSF and openICPSR returned server errors) and on 28 December 2026 (DataCite by title and authors, two GitHub searches): nothing.

## 3. What was improved
`code/` holds the chain. For each of five driving occupations it takes national employment from the BLS Occupational Employment Statistics file, multiplies it by the low and the high weight of Table 2, adds the 364,000 self-employed ride-share drivers as printed, and sums each end. The weights and the 364,000 are typed from the report into one input table. The comparison with the printed numbers reads its targets from `test/`; they never enter the computation.

## 4. How it was checked
- On the national file of May 2015: the employment of the five occupations equals Table 1 exactly; the totals equal Table 2's when rounded to tens (2,196,942 against the printed 2,196,940; 3,089,990 against 3,089,990); both ends match Box 1 (2.197 and 3.090 million against 2.2 and 3.1, within 4 percent and rounding to the printed digit).
- The low end is the unrounded sum: it takes 0.9 times 364,000, or 327,600, where Table 2's row prints 328,000. Rounding that row first would give 2,197,342, which does not equal the printed total.
- Planted errors fail as they should: the self-employed row rounded as printed before the sum, swapped weights for light truck drivers, the self-employed drivers left out, and a wrong occupation code (53-3031, driver/sales workers, fails Table 1 and gives 2.12 to 2.84 million, a miss on both ends).
- The Box 1 rule alone cannot tell the release apart: the national file of May 2016 also gives a range that rounds to 2.2 to 3.1 (2.23 to 3.15 million). The exact Table 1 check and the Table 2 check to the ten both fail on that file, and the run then stops with an error.
- Diagnostics: the BLS state tables of May 2015, summed over the 50 states and DC, give 2.19 to 3.08 million; they equal Table 1 exactly for two of five occupations, fall short for the two with a suppressed state figure, and are 30 above for taxi drivers.
- A second check by a separate agent built its own version from the frozen note, the report and the inputs before reading this code, and got the same two numbers. It found that the Table 2 check compared within 4 percent, not to the ten as the frozen choice says, and that a failed check did not stop the run. Both were fixed; the result did not move.
- The run gave the same files from a clean copy.

## 5. What it does not do
It does not rebuild the weights, which the report calls its own judgments, nor the 364,000 self-employed drivers, whose derivation from two cited papers is only sketched (footnote 30). It does not compute the report's shares of jobs by wage group. It is not a net estimate of jobs, as the report says of its own number.

## 6. Choices the paper does not state
Total employment of detailed occupations in the national file; no rounding before the sum (Table 2's total is the sum rounded to tens); the low end takes all low weights and the high end all high weights. For the state-table diagnostic only: 50 states and DC, territories left out, suppressed cells counted as missing. Details in `out/choices.tsv`.

## 7. How to get the data
BLS Occupational Employment Statistics, national estimates, May 2015: https://www.bls.gov/oes/special-requests/oesm15nat.zip, listed on https://www.bls.gov/oes/tables.htm. Free, no sign-in; bls.gov refuses scripted downloads, so it is downloaded in a browser. The copy used here (downloaded 29 December 2026) has sha256 cd82bfc9f3fa9df41099cd88cc1116eee645f5d5c7878c408e97a6dd12cabb0c and holds `national_M2015_dl.xlsx` and `field_descriptions.xlsx`; the code reads the first. The state tables of May 2015 (`oesm15st.zip`) and the national file of May 2016 (`national_M2016_dl.xlsx`), used as diagnostics, come from the same page, downloaded in a browser. The repository holds no data.

## 8. How to run it
Python 3 with openpyxl. From the folder `improved/`, put `oesm15nat.zip` in `inputs/bls/` (the typed table `inputs/printed_inputs.tsv` is already there), then:

    python3 code/run_all.py inputs       # results, checks and the comparison with the report, in out/
    python3 test/test_chain.py inputs    # the arithmetic on printed Table 1 and the planted errors

The diagnostics on the state tables of May 2015 and the national file of May 2016 run too when `oesm15st.zip` and `national_M2016_dl.xlsx` are put in `inputs/bls/`.

## 9. Files
All in `improved/`: `code/chain.py` (the chain), `code/run_all.py` (one command), `test/test_chain.py` and `test/targets.tsv` (tests and the printed targets), `inputs/printed_inputs.tsv` (the replacement weights of Table 2 and the 364,000 self-employed drivers, typed from the report: inputs as printed), `inputs/SOURCES.tsv` (each input, its address and hash), `out/` (results, checks, choices and test output), `log/frozen.txt` (the note written before any result).

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 5 of 6, does not change.
