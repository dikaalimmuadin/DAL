import csv, os, statistics as st
from datetime import datetime

BASE = os.path.expanduser("~/Tugas/DAL/hasil/alternatif_solusi")
EX = list(csv.DictReader(open(f"{BASE}/summary_pembanding_exact.csv", encoding="utf-8")))
HE = list(csv.DictReader(open(f"{BASE}/summary_pembanding_heuristic.csv", encoding="utf-8")))
OUT = f"{BASE}/summary_alternatif.txt"

L = []
w = L.append
w("=" * 70)
w("RINGKASAN HASIL ALTERNATIF SOLUSI (FALLBACK LOCAL SEARCH)")
w(f"Dibuat: {datetime.now():%Y-%m-%d %H:%M}")
w("=" * 70)

# ---------- EXACT ----------
w("")
w("1. TRACK EXACT (batas 60 detik per instance)")
w("-" * 70)
n_ex = len(EX)
kap_solved = sum(1 for r in EX if r["kapoce_status"] == "SOLVED")
kap_to = sum(1 for r in EX if r["kapoce_status"] == "TIMEOUT")
goat_solved = sum(1 for r in EX if r["goat_status"] == "SOLVED")
goat_to = sum(1 for r in EX if r["goat_status"] == "TIMEOUT")
alt_valid = sum(1 for r in EX if r["alt_status"] == "LS_FALLBACK")
w(f"Total instance                : {n_ex}")
w(f"KaPoCE   selesai / timeout    : {kap_solved} / {kap_to}")
w(f"GOAT     selesai / timeout    : {goat_solved} / {goat_to}")
w(f"Alternatif menghasilkan solusi valid : {alt_valid} dari {n_ex}")

sel = [int(r["selisih_alt_vs_best"]) for r in EX if r["selisih_alt_vs_best"] != ""]
tanpa = n_ex - len(sel)
w("")
w(f"Instance dengan acuan optimum : {len(sel)}")
w(f"Instance tanpa acuan          : {tanpa}  (tidak ada solver yang selesai)")
if sel:
    w(f"Selisih rata-rata (edit)      : {st.mean(sel):.3f}")
    w(f"Selisih median                : {st.median(sel)}")
    w(f"Selisih maksimum              : {max(sel)}")
    w(f"Jumlah optimal (selisih 0)    : {sum(1 for x in sel if x == 0)} dari {len(sel)}")

w("")
w("Tabel per instance (hanya yang punya acuan):")
w(f"{'instance':<14}{'KaPoCE':>10}{'GOAT':>10}{'alt':>10}{'best':>10}{'selisih':>10}")
for r in EX:
    if r["selisih_alt_vs_best"] == "":
        continue
    kp = r["kapoce_edits"] or "-"
    gt = r["goat_edits"] or "-"
    w(f"{r['instance']:<14}{kp:>10}{gt:>10}{r['alt_edits']:>10}{r['best_asli']:>10}{r['selisih_alt_vs_best']:>10}")

tanpa_list = [r["instance"] for r in EX if r["selisih_alt_vs_best"] == ""]
if tanpa_list:
    w("")
    w("Instance tanpa acuan (alternatif memberi solusi valid, kualitas tidak diketahui):")
    for i in tanpa_list:
        w(f"  - {i}")

# ---------- HEURISTIC ----------
w("")
w("")
w("2. TRACK HEURISTIC (batas 30 detik per instance)")
w("-" * 70)
w(f"Jumlah instance yang diuji alternatif : {len(HE)}")
w("CATATAN: hanya 6 instance GOAT kecil (n <= 1190). Bukan 100 instance.")
w("")

def skor_list(col):
    return [float(r[col]) for r in HE if r[col] != ""]

for nama, col in [("KaPoCE", "kapoce_skor"), ("GOAT", "goat_skor"), ("Alternatif", "alt_skor")]:
    s = skor_list(col)
    if s:
        w(f"{nama:<12}: valid {len(s)} dari {len(HE)}, skor rata-rata {st.mean(s):.4f}")
    else:
        w(f"{nama:<12}: tidak ada hasil valid pada instance ini")

w("")
w(f"{'instance':<14}{'KaPoCE':>12}{'GOAT':>12}{'alt':>12}{'s_min':>10}")
for r in HE:
    kp = r["kapoce_skor"] or "-"
    gt = r["goat_skor"] or "-"
    al = r["alt_skor"] or "-"
    w(f"{r['instance']:<14}{kp:>12}{gt:>12}{al:>12}{r['s_min']:>10}")

w("")
w("Skor = 100 * s_min / s. Skor 100 berarti sama dengan solusi terkecil yang diketahui.")

# ---------- CATATAN ----------
w("")
w("3. CATATAN")
w("-" * 70)
w("- Fallback adalah mekanisme keamanan: memberi solusi valid saat solver gagal.")
w("- Pada instance yang diselesaikan solver asli, fallback tidak lebih baik.")
w("- Angka waktu dan skor berasal dari batas waktu yang lebih pendek dari PACE resmi.")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
print("tersimpan:", OUT)
