import csv, os

SRC = os.path.expanduser("~/fallback/fallback_ls.csv")
OUT = os.path.expanduser("~/Tugas/DAL/hasil/alternatif_solusi/exact/results_alt_exact.csv")

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["track", "instance", "n", "m", "solver", "status", "edits", "wall_s", "note"])
    for r in csv.DictReader(open(SRC, encoding="utf-8")):
        acuan = r["k_optimal_diketahui"]
        note = f"acuan={acuan}" if acuan else "tanpa acuan"
        w.writerow(["exact", r["instance"], r["n"], r["m"], "ls_fallback",
                    "LS_FALLBACK", r["k_local_search"], r["waktu_s"], note])
print("tersimpan:", OUT)
