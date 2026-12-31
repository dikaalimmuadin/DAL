import csv, os, re

SRC = os.path.expanduser("~/fallback/heur_out.txt")
OUT = os.path.expanduser("~/Tugas/DAL/hasil/alternatif_solusi/heuristic/results_alt_heuristic.csv")
pat = re.compile(r"(heur\d+)\.gr n (\d+) m (\d+) k_ls (\d+).*valid (True|False) t ([\d.]+)")

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["track", "instance", "n", "m", "solver", "status", "edits", "wall_s", "note"])
    for line in open(SRC, encoding="utf-8"):
        m = pat.search(line)
        if not m:
            continue
        inst, n, mm, k, valid, t = m.groups()
        status = "LS_FALLBACK" if valid == "True" else "INVALID"
        w.writerow(["heuristic", inst + ".gr", n, mm, "ls_fallback",
                    status, k, t, "seed=0"])
print("tersimpan:", OUT)
