import csv, glob, os

H = os.path.expanduser("~/Tugas/DAL/hasil")
ALT = f"{H}/alternatif_solusi"

orig = {}
for r in csv.DictReader(open(glob.glob(f"{H}/heuristic/results_heuristic_*.csv")[0], encoding="utf-8")):
    orig[(r["instance"], r["solver"])] = r

alt = {}
for r in csv.DictReader(open(f"{ALT}/heuristic/results_alt_heuristic.csv", encoding="utf-8")):
    alt[(r["instance"], r["solver"])] = r

def ok_edits(r):
    if r and r.get("status") == "OK" and r.get("edits"):
        return int(r["edits"])
    return None

insts = sorted({k[0] for k in alt})

with open(f"{ALT}/summary_pembanding_heuristic.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["instance", "kapoce_edits", "kapoce_skor", "goat_edits", "goat_skor",
                "alt_edits", "alt_skor", "s_min"])
    for i in insts:
        k = ok_edits(orig.get((i, "kapoce")))
        g = ok_edits(orig.get((i, "goat")))
        a = alt.get((i, "ls_fallback"), {})
        ae = int(a["edits"]) if a.get("edits") else None
        cand = [x for x in (k, g, ae) if x is not None]
        smin = min(cand) if cand else None
        def skor(x):
            return round(100 * smin / x, 4) if (x and smin) else ""
        w.writerow([i, k or "", skor(k), g or "", skor(g), ae or "", skor(ae), smin or ""])
print("tersimpan:", f"{ALT}/summary_pembanding_heuristic.csv")
