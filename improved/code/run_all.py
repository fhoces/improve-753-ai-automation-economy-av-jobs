"""One command: python3 code/run_all.py <inputs folder> [out folder]

Main input: the BLS OES national file of May 2015 (inputs/bls/national_M2015_dl.xlsx or inputs/bls/oesm15nat.zip).
Without it the main result is not computed; the two stand-ins are run as diagnostics that can only explain a miss.
"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chain

def match(value, target, digits):
    """Frozen rule: within 4 percent, same sign, and rounds to the printed digits."""
    band = abs(value - target) <= 0.04 * abs(target) and (value > 0) == (target > 0)
    rounds = round(value, digits) == round(target, digits)
    return band and rounds, band, rounds

def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: python3 code/run_all.py <inputs folder> [out folder]")
    inp = sys.argv[1]
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "out")
    os.makedirs(out, exist_ok=True)
    printed = os.path.join(inp, "printed_inputs.tsv")
    if not os.path.exists(printed):
        raise SystemExit(f"STOP: missing {printed}")
    rows = chain.read_printed(printed)
    codes = [r["occ_code"] for r in rows if r["employment_if_not_bls"] is None]
    # targets are read from test/ for the comparison only; they never enter the computation
    with open(os.path.join(here, "test", "targets.tsv"), newline="") as f:
        targets = {r["name"]: float(r["value"]) for r in csv.DictReader(f, delimiter="\t")}

    checks, results = [], []
    main_file = None
    for cand in ("bls/national_M2015_dl.xlsx", "bls/oesm15nat.zip"):
        if os.path.exists(os.path.join(inp, cand)):
            main_file = os.path.join(inp, cand)
            break

    def run(label, emp, status):
        low, high, parts = chain.threatened(rows, emp)
        results.append((label, status, low, high, parts))
        return low, high

    if main_file:
        emp = chain.national_employment(main_file, set(codes))
        low, high = run("national May 2015 (the report's release)", emp, "MAIN")
        for c in codes:
            t = targets[f"table1_{c}"]
            ok = emp.get(c) == t
            checks.append(f"Table 1 employment {c}: ours {emp.get(c):,.0f}, printed {t:,.0f}: {'passed' if ok else 'FAILED'} (exact)")
        for end, val, key in (("low", low, "box1_low_million"), ("high", high, "box1_high_million")):
            ok, band, rnd = match(val / 1e6, targets[key], 1)
            checks.append(f"Box 1 {end} end: ours {val/1e6:.4f} million, printed {targets[key]} million: "
                          f"{'passed' if ok else 'FAILED'} (4 percent band {'in' if band else 'out'}, rounds to printed digit {'yes' if rnd else 'no'})")
        for end, val, key in (("low", low, "table2_total_low"), ("high", high, "table2_total_high")):
            # choice C3: the printed total is the unrounded sum rounded to tens
            ok = round(val, -1) == targets[key]
            checks.append(f"Table 2 total {end}: ours {val:,.0f}, printed {targets[key]:,.0f}: {'passed' if ok else 'FAILED'} (equal when rounded to tens)")
    else:
        checks.append("MAIN INPUT MISSING: BLS OES national, May 2015 (national_M2015_dl.xlsx in "
                      "https://www.bls.gov/oes/special-requests/oesm15nat.zip). Put it in <inputs>/bls/. Main result NOT computed.")

    # stand-ins: diagnostics only (frozen gate decision)
    a = os.path.join(inp, "bls/oesm15st.zip")
    if os.path.exists(a):
        emp, supp, nareas = chain.state_sum_employment(a, set(codes))
        run("STAND-IN A: May 2015 state tables, sum over 50 states and DC", emp, "diagnostic only")
        for c in codes:
            checks.append(f"diagnostic, stand-in A, {c}: state sum {emp[c]:,.0f} over {nareas[c]} areas, {supp[c]} suppressed; "
                          f"printed national {targets[f'table1_{c}']:,.0f}; gap {emp[c]-targets[f'table1_{c}']:+,.0f}")
    b = os.path.join(inp, "bls/national_M2016_dl.xlsx")
    if os.path.exists(b):
        emp = chain.national_employment(b, set(codes))
        run("STAND-IN B: national May 2016", emp, "diagnostic only")
        for c in codes:
            checks.append(f"diagnostic, stand-in B, {c}: May 2016 {emp[c]:,.0f}; printed May 2015 {targets[f'table1_{c}']:,.0f}")

    with open(os.path.join(out, "results.tsv"), "w") as f:
        f.write("run\tstatus\tlow\thigh\tlow_million\thigh_million\n")
        for label, status, low, high, _ in results:
            f.write(f"{label}\t{status}\t{low:.1f}\t{high:.1f}\t{low/1e6:.4f}\t{high/1e6:.4f}\n")
    with open(os.path.join(out, "by_occupation.tsv"), "w") as f:
        f.write("run\tocc_code\toccupation\temployment\tlow\thigh\n")
        for label, _, _, _, parts in results:
            for p in parts:
                f.write(f"{label}\t{p[0]}\t{p[1]}\t{p[2]:.0f}\t{p[3]:.1f}\t{p[4]:.1f}\n")
    with open(os.path.join(out, "checks.txt"), "w") as f:
        f.write("\n".join(checks) + "\n")
    print("\n".join(checks))
    for label, status, low, high, _ in results:
        print(f"{status}: {label}: {low/1e6:.3f} to {high/1e6:.3f} million")
    if any("FAILED" in c for c in checks if not c.startswith("diagnostic")):
        raise SystemExit("A check on the main file FAILED: see the lines above.")

if __name__ == "__main__":
    main()
