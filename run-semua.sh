#!/bin/bash
# Menjalankan seluruh pipeline: exact (lanjut), heuristic 30 s, lalu validasi.
cd ~/Tugas/DAL || exit 1
mkdir -p log hasil/validasi
echo "[$(date +%T)] MULAI"

# 1. EXACT: lanjutkan dari CSV terakhir, batas 300 detik, simpan solusi
CSV=$(ls -t "$PWD"/hasil/exact/*.csv 2>/dev/null | head -1)
if [ -n "$CSV" ]; then
  echo "[$(date +%T)] Exact: lanjut dari $CSV"
  T_EXACT=300 EXTRA="--resume $CSV --keep-solutions" bash jalankan-semua.sh exact
else
  echo "[$(date +%T)] Exact: tidak ada CSV, mulai baru"
  T_EXACT=300 EXTRA="--keep-solutions" bash jalankan-semua.sh exact
fi

# 2. HEURISTIC: batas 30 detik, simpan solusi
[ -f log/heuristic.txt ] && mv log/heuristic.txt log/heuristic-sebelumnya.txt
echo "[$(date +%T)] Heuristic 30 s"
T_HEUR=30 EXTRA="--keep-solutions" bash jalankan-semua.sh heur

# 3. VALIDASI kedua track
for trk in exact heuristic; do
  echo "[$(date +%T)] Validasi $trk"
  python3 validasi-solusi.py --bench benchmark-pace-2021 \
    --sol-root "$PWD/hasil/$trk/solutions" \
    --inst-exact "$PWD/kapoce/instances/exact" --inst-heur "$PWD/kapoce/instances/heur" \
    --out "$PWD/hasil/validasi/$trk" || echo "validasi $trk gagal"
done

echo "[$(date +%T)] SELESAI. Semua hasil ada di ~/Tugas/DAL/hasil/"
