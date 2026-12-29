"""Box 1 of the report: jobs threatened or substantially altered by automated vehicles.

Each occupation: employment x replacement weight (low and high end), summed without rounding (frozen choice C3).
"""
import csv, io, zipfile

def read_printed(path):
    """Weights and the self-employed count, as printed in Tables 1 and 2 of the report."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for r in rows:
        r["weight_low"] = float(r["weight_low"])
        r["weight_high"] = float(r["weight_high"])
        r["employment_if_not_bls"] = int(r["employment_if_not_bls"]) if r["employment_if_not_bls"] else None
    return rows

def _sheet_rows(xlsx_bytes):
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(xlsx_bytes), read_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    head = [str(h).strip().upper() for h in next(it)]
    for r in it:
        yield dict(zip(head, r))

def _read_member(path, suffix):
    if path.lower().endswith(".zip"):
        z = zipfile.ZipFile(path)
        names = [n for n in z.namelist() if n.lower().endswith(suffix)]
        # the BLS zips also hold field_descriptions.xlsx: keep the data file only
        names = [n for n in names if "field_descriptions" not in n.lower()]
        if len(names) != 1:
            raise SystemExit(f"STOP: expected one file ending {suffix} in {path}, found {names}")
        return z.read(names[0])
    with open(path, "rb") as f:
        return f.read()

def _num(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return None  # "**" suppressed, "#" and similar

def national_employment(path, codes):
    """TOT_EMP of detailed occupations in a BLS OES national file (choices C1, C2)."""
    out = {}
    for r in _sheet_rows(_read_member(path, ".xlsx")):
        code = str(r.get("OCC_CODE", "")).strip()
        if code in codes and str(r.get("OCC_GROUP", "")).strip().lower() == "detailed":
            if code in out:
                raise SystemExit(f"STOP: code {code} appears twice in {path}")
            out[code] = _num(r.get("TOT_EMP"))
    return out

def state_sum_employment(path, codes):
    """Stand-in A: TOT_EMP summed over the 50 states and DC, AREA 01 to 56 (choice C4). Returns sums and suppressed counts."""
    out = {c: 0.0 for c in codes}
    suppressed = {c: 0 for c in codes}
    areas = {c: set() for c in codes}
    for r in _sheet_rows(_read_member(path, "_dl.xlsx")):
        code = str(r.get("OCC_CODE", "")).strip()
        if code not in codes or str(r.get("OCC_GROUP", "")).strip().lower() != "detailed":
            continue
        area = int(str(r.get("AREA")).strip())
        if not 1 <= area <= 56:
            continue
        areas[code].add(area)
        v = _num(r.get("TOT_EMP"))
        if v is None:
            suppressed[code] += 1
        else:
            out[code] += v
    return out, suppressed, {c: len(a) for c, a in areas.items()}

def threatened(rows, employment):
    """Low and high end of jobs threatened; employment maps code -> count for the BLS occupations."""
    low = high = 0.0
    parts = []
    for r in rows:
        emp = r["employment_if_not_bls"] if r["employment_if_not_bls"] is not None else employment.get(r["occ_code"])
        if emp is None:
            raise SystemExit(f"STOP: no employment for {r['occ_code']} {r['occupation']}")
        lo, hi = emp * r["weight_low"], emp * r["weight_high"]
        parts.append((r["occ_code"], r["occupation"], emp, lo, hi))
        low += lo
        high += hi
    return low, high, parts
