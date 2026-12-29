"""Tests: python3 test/test_chain.py <inputs folder>

The arithmetic step runs on the employment printed in Table 1 and must give Table 2's totals.
Planted errors T1 to T4 (frozen note) must fail.
"""
import csv, os, sys, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "code"))
import chain

inp = sys.argv[1]
rows = chain.read_printed(os.path.join(inp, "printed_inputs.tsv"))
with open(os.path.join(HERE, "targets.tsv"), newline="") as f:
    T = {r["name"]: float(r["value"]) for r in csv.DictReader(f, delimiter="\t")}
emp = {k[len("table1_"):]: v for k, v in T.items() if k.startswith("table1_")}

def table2_ok(low, high):
    return round(low, -1) == T["table2_total_low"] and round(high, -1) == T["table2_total_high"]

results = []
def expect(name, cond):
    results.append((name, cond)); print(("PASS " if cond else "FAIL ") + name)

low, high, _ = chain.threatened(rows, emp)
expect(f"printed Table 1 through our arithmetic gives Table 2 to the ten ({low:,.1f}, {high:,.1f})", table2_ok(low, high))

# T1 (corrected after the freeze): the self-employed product rounded to the thousand, as printed in its row, before the sum
lo1 = sum(round(e * r["weight_low"], -3) if r["employment_if_not_bls"] else e * r["weight_low"] for r in rows
          for e in [r["employment_if_not_bls"] or emp[r["occ_code"]]])
expect(f"T1 the rounded self-employed row is caught ({lo1:,.0f})", not table2_ok(lo1, high))

# T2: low and high weights of light truck drivers swapped
r2 = copy.deepcopy(rows)
for r in r2:
    if r["occ_code"] == "53-3033":
        r["weight_low"], r["weight_high"] = r["weight_high"], r["weight_low"]
expect("T2 swapped weights are caught", not table2_ok(*chain.threatened(r2, emp)[:2]))

# T3: self-employed drivers left out
r3 = [r for r in rows if r["employment_if_not_bls"] is None]
expect("T3 dropping the self-employed is caught", not table2_ok(*chain.threatened(r3, emp)[:2]))

# T4: wrong code 53-3031 in place of 53-3033, on a BLS national file
for fname, exact in (("bls/national_M2015_dl.xlsx", True), ("bls/oesm15nat.zip", True), ("bls/national_M2016_dl.xlsx", False)):
    p = os.path.join(inp, fname)
    if not os.path.exists(p):
        continue
    got = chain.national_employment(p, {"53-3031", "53-3033"})
    if exact:  # the report's release: the Table 1 check must fail with the wrong code and pass with the right one
        expect("T4 right code passes the Table 1 check", got["53-3033"] == emp["53-3033"])
        expect("T4 wrong code fails the Table 1 check", got["53-3031"] != emp["53-3033"])
    else:      # a stand-in: the wrong code must be far outside the 4 percent band of the right one
        expect(f"T4 on stand-in B: 53-3031 ({got['53-3031']:,.0f}) is outside 4 percent of 53-3033 ({got['53-3033']:,.0f})",
               abs(got["53-3031"] - got["53-3033"]) > 0.04 * got["53-3033"])
    break

sys.exit(0 if all(c for _, c in results) else 1)
