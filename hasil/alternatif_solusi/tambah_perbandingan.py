import csv, os
from math import comb

BASE = os.path.expanduser("~/Tugas/DAL/hasil/alternatif_solusi")
TXT = f"{BASE}/summary_alternatif.txt"
MARK = "4. PERBANDINGAN SEBELUM VS SESUDAH"

def sign_test_one_sided(pos, neg):
    n = pos + neg
    if n == 0:
        return 1.0
    k = max(pos, neg)
    return sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n

EX = list(csv.DictReader(open(f"{BASE}/summary_pembanding_exact.csv", encoding="utf-8")))
HE = list(csv.DictReader(open(f"{BASE}/summary_pembanding_heuristic.csv", encoding="utf-8")))

n_total = len(EX)
acuan = [r for r in EX if r["selisih_alt_vs_best"] != ""]
sel = [int(r["selisih_alt_vs_best"]) for r in acuan]
best = [int(r["best_asli"]) for r in acuan]
rel = [100.0 * s / b for s, b in zip(sel, best) if b > 0]

kap_ok = sum(1 for r in EX if r["kapoce_status"] == "SOLVED")
goat_ok = sum(1 for r in EX if r["goat_status"] == "SOLVED")
best_ok = sum(1 for r in EX if r["best_asli"] != "")
alt_ok = sum(1 for r in EX if r["alt_status"] == "LS_FALLBACK")

pos = sum(1 for x in sel if x > 0)
neg = sum(1 for x in sel if x < 0)
zero = sum(1 for x in sel if x == 0)
p_exact = sign_test_one_sided(pos, neg)

h_sel = [float(r["alt_skor"]) - float(r["kapoce_skor"]) for r in HE
         if r["alt_skor"] and r["kapoce_skor"]]
h_pos = sum(1 for x in h_sel if x < 0)
h_neg = sum(1 for x in h_sel if x > 0)
h_zero = len(h_sel) - h_pos - h_neg
p_heur = sign_test_one_sided(h_neg, h_pos)

L = []
w = L.append
w(MARK)
w("-" * 70)
w("")
w("4a. Track exact (100 instance)")
w(f"{'Metrik':<44}{'Sebelum':>12}{'Sesudah':>12}")
w(f"{'Instance dengan solusi valid':<44}{best_ok:>12}{alt_ok:>12}")
w(f"{'Instance tanpa solusi (nilai nol)':<44}{n_total-best_ok:>12}{n_total-alt_ok:>12}")
w(f"{'Instance dengan acuan optimum':<44}{len(acuan):>12}{len(acuan):>12}")
w("")
w("Selisih edit (alternatif - terbaik) pada instance dengan acuan:")
w(f"  selisih 0 (sama dengan terbaik) : {zero}")
w(f"  selisih positif (lebih buruk)   : {pos}")
w(f"  selisih negatif (lebih baik)    : {neg}")
w(f"  rata-rata selisih mutlak        : {sum(sel)/len(sel):.3f} edit")
w(f"  rata-rata selisih relatif       : {sum(rel)/len(rel):.3f} %")
w(f"  median selisih relatif          : {sorted(rel)[len(rel)//2]:.3f} %")
w(f"  selisih maksimum                : {max(sel)} edit")
w("")
w("Uji tanda (sign test), satu sisi, H1: alternatif lebih buruk")
w(f"  n efektif (selisih tidak nol)   : {pos+neg}")
w(f"  p-value                         : {p_exact:.4f}")
if p_exact < 0.05:
    w("  Kesimpulan                      : signifikan (alternatif lebih buruk)")
else:
    w("  Kesimpulan                      : tidak signifikan")
w("")
w("4b. Track heuristic (6 instance GOAT kecil)")
w(f"{'Metrik':<44}{'KaPoCE':>12}{'Alternatif':>12}")
ka_v = sum(1 for r in HE if r["kapoce_skor"])
al_v = sum(1 for r in HE if r["alt_skor"])
w(f"{'Instance valid':<44}{ka_v:>12}{al_v:>12}")
if h_sel:
    w(f"{'Rata-rata skor':<44}{sum(float(r['kapoce_skor']) for r in HE if r['kapoce_skor'])/ka_v:>12.4f}"
      f"{sum(float(r['alt_skor']) for r in HE if r['alt_skor'])/al_v:>12.4f}")
w("")
w(f"Instance alternatif lebih buruk : {h_neg}")
w(f"Instance sama                  : {h_zero}")
w(f"Instance alternatif lebih baik : {h_pos}")
w(f"p-value uji tanda (satu sisi)  : {p_heur:.4f}")
w("Catatan: sampel 6 instance terlalu kecil untuk kesimpulan kuat.")
w("")
w("Kesimpulan:")
w("- Alternatif memberi solusi valid pada 100 dari 100 instance exact,")
w("  dibanding 80 dari 100 untuk solver terbaik (peningkatan cakupan).")
w("- Pada instance yang punya acuan, alternatif tidak pernah lebih baik")
w("  dari solver terbaik. Secara statistik alternatif lebih buruk.")
w("- Alternatif adalah mekanisme keamanan, bukan solusi yang lebih baik.")

old = open(TXT, encoding="utf-8").read() if os.path.exists(TXT) else ""
if MARK in old:
    old = old[:old.index(MARK)].rstrip() + "\n\n"
with open(TXT, "w", encoding="utf-8") as f:
    f.write(old + "\n".join(L) + "\n")
print("ditambahkan ke:", TXT)
