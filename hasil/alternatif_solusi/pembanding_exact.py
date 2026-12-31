import csv, glob, os

H = os.path.expanduser("~/Tugas/DAL/hasil")
ALT = f"{H}/alternatif_solusi"

def load(path):
    d = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        d[(r["instance"], r["solver"])] = r
    return d

orig = load(glob.glob(f"{H}/exact/results_exact_*.csv")[0])
alt = load(f"{ALT}/exact/results_alt_exact.csv")
insts = sorted({k[0] for k in list(orig) + list(alt)})

def solved_edits(r):
    if r and r.get("status") == "SOLVED" and r.get("edits"):
        return int(r["edits"])
    return None

with open(f"{ALT}/summary_pembanding_exact.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["instance", "kapoce_status", "kapoce_edits", "goat_status", "goat_edits",
                "alt_status", "alt_edits", "best_asli", "selisih_alt_vs_best", "catatan"])
    for i in insts:
        k = orig.get((i, "kapoce"), {})
        g = orig.get((i, "goat"), {})
        a = alt.get((i, "ls_fallback"), {})
        ke, ge = solved_edits(k), solved_edits(g)
        cand = [x for x in (ke, ge) if x is not None]
        best = min(cand) if cand else ""
        ae = a.get("edits", "")
        sel = int(ae) - best if (ae and best != "") else ""
        catatan = "tanpa acuan" if best == "" else ""
        w.writerow([i, k.get("status", ""), k.get("edits", ""),
                    g.get("status", ""), g.get("edits", ""),
                    a.get("status", ""), ae, best, sel, catatan])
print("tersimpan:", f"{ALT}/summary_pembanding_exact.csv")
