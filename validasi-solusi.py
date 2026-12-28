#!/usr/bin/env python3
"""Validasi ulang semua file .sol (struktur: <sol-root>/<solver>/<instance>.sol)."""
import argparse, csv, os, sys, time, glob
from statistics import mean

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench", required=True)
    ap.add_argument("--sol-root", required=True)
    ap.add_argument("--inst-exact", required=True)
    ap.add_argument("--inst-heur", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    sys.path.insert(0, os.path.expanduser(args.bench))
    import bench_common as C
    os.makedirs(args.out, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    csv_path = os.path.join(args.out, f"validasi_{stamp}.csv")
    txt_path = os.path.join(args.out, f"ringkasan_{stamp}.txt")
    rows, cache = [], {}
    for solver_dir in sorted(glob.glob(os.path.join(args.sol_root, "*"))):
        if not os.path.isdir(solver_dir):
            continue
        solver = os.path.basename(solver_dir)
        for sol in sorted(glob.glob(os.path.join(solver_dir, "*.sol"))):
            name = os.path.basename(sol)[:-4] + ".gr"
            inst_dir = args.inst_heur if name.startswith("heur") else args.inst_exact
            inst = os.path.join(inst_dir, name)
            if not os.path.isfile(inst):
                rows.append([solver, name, "", "", "INSTANCE_TIDAK_ADA", ""])
                continue
            if inst not in cache:
                cache[inst] = C.load_graph(inst)
            ok, k, msg = C.validate(cache[inst], sol)
            rows.append([solver, name, k if ok else "", os.path.getsize(sol),
                         "VALID" if ok else "INVALID", "" if ok else msg])
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["solver", "instance", "k", "ukuran_sol_byte", "status", "keterangan"])
        w.writerows(rows)
    lines = [f"Validasi solusi | {stamp}", f"Total file: {len(rows)}", ""]
    for solver in sorted({r[0] for r in rows}):
        rs = [r for r in rows if r[0] == solver]
        valid = [r for r in rs if r[4] == "VALID"]
        invalid = [r for r in rs if r[4] == "INVALID"]
        miss = [r for r in rs if r[4] == "INSTANCE_TIDAK_ADA"]
        ks = [r[2] for r in valid]
        lines.append(f"{solver}: total={len(rs)}  valid={len(valid)}  invalid={len(invalid)}  instance_tidak_ada={len(miss)}")
        if ks:
            lines.append(f"    rata-rata k (valid) = {mean(ks):.2f}   min k = {min(ks)}   maks k = {max(ks)}")
        for r in invalid:
            lines.append(f"    INVALID {r[1]}: {r[5]}")
        lines.append("")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))
    print(f"CSV      : {csv_path}")
    print(f"Ringkasan: {txt_path}")

if __name__ == "__main__":
    main()
