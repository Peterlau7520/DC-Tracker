"""Add power_2027_mw (Epoch facility power expected by end of 2027) to the Epoch sites file."""
import csv, sys
src, ms_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
CUT = "2027-12-31"
ms = {}
for line in open(ms_path):
    if line.strip():
        n, d, p = line.strip().split("|")
        ms.setdefault(n, []).append((d, float(p)))
rows = list(csv.DictReader(open(src, encoding="utf-8")))
cols = list(rows[0].keys())
cols.insert(cols.index("power_planned_mw") + 1, "power_2027_mw")
for r in rows:
    now, planned = float(r["power_now_mw"]), float(r["power_planned_mw"])
    if float(r["future_mw"]) <= 0:
        p = now
    elif r["site"] in ms:
        due = [pw for d, pw in ms[r["site"]] if d <= CUT]
        p = max(due[-1] if due else now, now)
    else:  # no milestone list (outside the US): use the final milestone date
        p = planned if r["planned_by"] <= CUT else now
    r["power_2027_mw"] = round(min(max(p, now), planned), 2)
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
print("wrote", out, len(rows))
