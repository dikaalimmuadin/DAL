#!/bin/bash
# Menjalankan benchmark exact dan heuristic untuk KaPoCE dan GOAT.
# Pemakaian:  bash jalankan-semua.sh [exact|heur|all]     (default: all)
set -euo pipefail

ROOT="${ROOT:-$HOME/Tugas/DAL}"
BENCH="$ROOT/benchmark-pace-2021"
KAPOCE_DIR="$ROOT/kapoce"
GOAT_DIR="$ROOT/goat"
LOG_DIR="$ROOT/log"
OUT_DIR="$ROOT/hasil"
MODE="${1:-all}"

# Batas waktu (detik). Resmi PACE: exact 1800, heuristic 600.
T_EXACT="${T_EXACT:-60}"
T_HEUR="${T_HEUR:-30}"
EXTRA="${EXTRA:-}"                       # opsi tambahan, mis. "--limit 5"

# ---------- KaPoCE (sudah ter-build) ----------
KAPOCE_BIN_EXACT="$KAPOCE_DIR/build/exact"
KAPOCE_BIN_HEUR="$KAPOCE_DIR/build/heuristic"
KAPOCE_INST_EXACT="$KAPOCE_DIR/instances/exact"
KAPOCE_INST_HEUR="$KAPOCE_DIR/instances/heur"

# ---------- GOAT ----------
GOAT_BIN_EXACT="${GOAT_BIN_EXACT:-$GOAT_DIR/exact/exe_exact/main_exact}"
GOAT_BIN_HEUR="${GOAT_BIN_HEUR:-$GOAT_DIR/heuristic/exe_heuristic/main_heuristic}"
GOAT_CWD_EXACT="${GOAT_CWD_EXACT:-$GOAT_DIR/exact}"
GOAT_CWD_HEUR="${GOAT_CWD_HEUR:-$GOAT_DIR/heuristic}"
GOAT_CMD_EXACT="${GOAT_CMD_EXACT:-}"
GOAT_CMD_HEUR="${GOAT_CMD_HEUR:-}"
GOAT_INST_EXACT="$KAPOCE_INST_EXACT"     # kedua solver membaca instance yang sama
GOAT_INST_HEUR="$KAPOCE_INST_HEUR"

cek() {  # cek <label> <path> <tipe: file|dir>
  local label="$1" path="$2" tipe="$3"
  if [[ "$tipe" == file && ! -x "$path" ]]; then
    echo "[GAGAL] $label tidak ditemukan atau tidak bisa dijalankan: $path" >&2; exit 1
  fi
  if [[ "$tipe" == dir && ! -d "$path" ]]; then
    echo "[GAGAL] $label tidak ditemukan: $path" >&2; exit 1
  fi
}

jalankan() {  # jalankan <nama> <script_python> <kapoce_bin> <kapoce_inst> <goat_bin> <goat_inst> <goat_cwd> <T> <goat_cmd> <out_subdir>
  local nama="$1" script="$2" kbin="$3" kinst="$4" gbin="$5" ginst="$6" gcwd="$7" T="$8" gcmd="$9" sub="${10}"
  local args=(
    --timeout "$T"
    --solvers kapoce,goat --inst-source kapoce
    --kapoce-bin "$kbin" --kapoce-inst-dir "$kinst" --kapoce-cwd "$KAPOCE_DIR/config"
    --goat-bin "$gbin" --goat-inst-dir "$ginst" --goat-cwd "$gcwd"
    --out-dir "$OUT_DIR/$sub"
  )
  [[ -n "$gcmd" ]] && args+=(--goat-cmd "$gcmd")
  [[ -n "$EXTRA" ]] && read -ra extra_arr <<< "$EXTRA" && args+=("${extra_arr[@]}")
  echo "=== $nama dimulai $(date '+%F %T') ==="
  python3 "$BENCH/$script" "${args[@]}" 2>&1 | tee "$LOG_DIR/$nama.txt"
  echo "=== $nama selesai $(date '+%F %T') ==="
}

mkdir -p "$LOG_DIR" "$OUT_DIR"
cek "Folder benchmark" "$BENCH" dir
cek "KaPoCE exact" "$KAPOCE_BIN_EXACT" file
cek "KaPoCE heuristic" "$KAPOCE_BIN_HEUR" file
cek "Instance exact" "$KAPOCE_INST_EXACT" dir
cek "Instance heuristic" "$KAPOCE_INST_HEUR" dir
if [[ "$MODE" != heur ]]; then cek "GOAT exact" "$GOAT_BIN_EXACT" file; fi
if [[ "$MODE" != exact ]]; then cek "GOAT heuristic" "$GOAT_BIN_HEUR" file; fi

if [[ "$MODE" == exact || "$MODE" == all ]]; then
  jalankan "exact" bench_exact.py "$KAPOCE_BIN_EXACT" "$KAPOCE_INST_EXACT" \
    "$GOAT_BIN_EXACT" "$GOAT_INST_EXACT" "$GOAT_CWD_EXACT" "$T_EXACT" "$GOAT_CMD_EXACT" exact
fi
if [[ "$MODE" == heur || "$MODE" == all ]]; then
  jalankan "heuristic" bench_heuristic.py "$KAPOCE_BIN_HEUR" "$KAPOCE_INST_HEUR" \
    "$GOAT_BIN_HEUR" "$GOAT_INST_HEUR" "$GOAT_CWD_HEUR" "$T_HEUR" "$GOAT_CMD_HEUR" heuristic
fi
echo "Selesai. Log: $LOG_DIR   Hasil (CSV & tabel): $OUT_DIR"
