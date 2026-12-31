cd ~/Tugas/DAL
cat > README.md << 'EOF'
# Cluster Editing (PACE 2021): benchmark KaPoCE dan GOAT

Repo ini berisi pekerjaan untuk tugas CAL61AB3 (Desain Algoritma Lanjut). Isinya:
skrip untuk membangun dua solver peserta PACE 2021, menjalankan benchmark exact dan
heuristic pada 100 instance publik, memvalidasi setiap solusi, menguji usulan perbaikan
(fallback pencarian lokal), dan hasil yang dipakai di laporan.

## Isi repo

| Folder / file | Keterangan |
|---|---|
| `benchmark-pace-2021/` | Skrip benchmark (`bench_exact.py`, `bench_heuristic.py`, `bench_common.py`). Sumber: https://github.com/ugisugih/benchmark-pace-2021 (dengan satu perubahan lokal: pengecekan folder GOAT dilewati jika GOAT tidak dijalankan). |
| `kapoce/` | Kode solver KaPoCE. Sumber: https://github.com/kittobi1992/cluster_editing |
| `goat/exact/`, `goat/heuristic/` | Kode solver GOAT. Sumber: https://gitlab.fit.cvut.cz/pace-challenge/2021/goat/exact dan .../heuristic |
| `hasil/exact/` | CSV dan summary run exact (batas 60 detik). |
| `hasil/heuristic/` | CSV dan summary run heuristic (batas 30 detik). |
| `hasil/validasi/` | Hasil validasi ulang setiap file solusi. |
| `hasil/alternatif_solusi/` | Skrip konversi dan pembanding hasil, beserta summary (lihat bagian "Alternatif solusi"). |
| `perbaikan/` | Usulan perbaikan: fallback pencarian lokal, kode dan hasil (lihat bagian "Usulan perbaikan"). |
| `log/` | Log run. |
| `validasi-solusi.py` | Skrip validasi: menghitung ulang jumlah edit dan memeriksa cluster graph. |
| `jalankan-semua.sh` | Skrip pembungkus untuk menjalankan exact dan heuristic. |
| `run-semua.sh` | Skrip pipeline lengkap (exact, heuristic, validasi). |

Instance **tidak** ikut di repo karena ukurannya besar (sekitar 240 MB). Cara mengunduhnya ada di Langkah 3.

## Yang perlu dilakukan dari awal

Semua perintah dijalankan di Ubuntu (WSL) di Windows. Tutorial lengkap dengan penjelasan per baris ada di file tutorial terpisah.

1. **Pasang alat**
   ```bash
   sudo apt update
   sudo apt install -y git cmake g++ g++-13 build-essential libboost-program-options-dev libboost-dev python3 unzip
   ```
2. **Clone repo ini**
   ```bash
   cd ~/Tugas
   git clone https://github.com/dikaalimmuadin/DAL.git DAL
   cd DAL
   ```
   Jika folder `kapoce/`, `goat/`, atau `benchmark-pace-2021/` kosong setelah clone, ambil ulang masing-masing dari sumbernya (lihat tabel di atas).
3. **Download instance** (ke `kapoce/instances/`)
   ```bash
   cd ~/Tugas/DAL/kapoce/instances && bash download_instances.sh
   ls exact | wc -l    # harus 100
   ls heur | wc -l     # harus 100
   cd ~/Tugas/DAL
   ```
4. **Build KaPoCE**
   ```bash
   cd ~/Tugas/DAL/kapoce && mkdir -p build && cd build
   cmake .. -DCMAKE_BUILD_TYPE=RELEASE -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
     -DCMAKE_CXX_FLAGS="-include cstdint -include memory -include array"
   make -j$(nproc) 2>&1 | grep -m5 "error:"
   ls exact heuristic
   cd ~/Tugas/DAL
   ```
5. **Build GOAT**
   ```bash
   cd ~/Tugas/DAL/goat/exact
   make -f Makefile-exact compile CC="g++-13 -include cstdint -include vector -include memory" -j4
   cd ~/Tugas/DAL/goat/heuristic
   make -f Makefile-heuristic compile CC="g++-13 -include cstdint -include vector -include memory" -j4
   cd ~/Tugas/DAL
   ```
   Binary yang dipakai: `goat/exact/exe_exact/main_exact` dan `goat/heuristic/exe_heuristic/main_heuristic`.
6. **Uji satu instance**
   ```bash
   ./kapoce/build/exact < kapoce/instances/exact/exact001.gr | head -3
   ./goat/exact/exe_exact/main_exact < kapoce/instances/exact/exact001.gr | head -3
   ```
   Setiap baris output harus berupa dua angka `u v`.

## Menjalankan benchmark

Exact dan heuristic bisa dijalankan bersamaan (mesin dengan 4 core atau lebih).

```bash
cd ~/Tugas/DAL && mkdir -p log hasil/exact hasil/heuristic hasil/validasi
T_EXACT=60 EXTRA="--keep-solutions" nohup bash jalankan-semua.sh exact > log/pipe-exact.out 2>&1 &
T_HEUR=30 EXTRA="--keep-solutions" nohup bash jalankan-semua.sh heur  > log/pipe-heur.out  2>&1 &
sleep 5 && pgrep -af bench_ | wc -l      # harus menampilkan 2
```

Pantau progres:

```bash
echo "Exact    : $(grep -o '\[ *[0-9]*/100\]' log/exact.txt | tail -1)"
echo "Heuristic: $(grep -o '\[ *[0-9]*/100\]' log/heuristic.txt | tail -1)"
echo "Proses aktif: $(pgrep -af bench_ | wc -l)"    # 0 berarti selesai
```

Perkiraan waktu sekitar 3 jam. Jangan tutup Ubuntu dan jangan biarkan laptop sleep.

## Validasi

Jalankan setelah `Proses aktif` = 0:

```bash
python3 validasi-solusi.py --bench benchmark-pace-2021 \
  --sol-root $PWD/hasil/exact/solutions \
  --inst-exact $PWD/kapoce/instances/exact --inst-heur $PWD/kapoce/instances/heur \
  --out $PWD/hasil/validasi/exact

python3 validasi-solusi.py --bench benchmark-pace-2021 \
  --sol-root $PWD/hasil/heuristic/solutions \
  --inst-exact $PWD/kapoce/instances/exact --inst-heur $PWD/kapoce/instances/heur \
  --out $PWD/hasil/validasi/heuristic
```

## Cara membaca hasil

- `hasil/exact/summary_exact_*.txt` dan `results_exact_*.csv`: data dan peringkat exact.
- `hasil/heuristic/summary_heuristic_*.txt`: tabel dan peringkat heuristic.
- `hasil/validasi/*/ringkasan_*.txt`: bukti validitas setiap solver.
- `hasil/*/solutions/`: file solusi `.sol` per instance dan solver.

Status run dan arti INVALID:
- **SOLVED / OK**: solusi lengkap dan sudah divalidasi ulang (VALID).
- **TIMEOUT / NO_OUTPUT**: solver tidak selesai dalam batas waktu. File `.sol` yang tersimpan berukuran **0 byte**. Validator membandingkannya dengan graf asli, sehingga muncul pesan INVALID. Instance tersebut dicatat sebagai tidak terselesaikan, bukan sebagai solusi yang salah.

## Usulan perbaikan: fallback pencarian lokal

Folder `perbaikan/` berisi usulan untuk mengisi instance yang tidak punya solusi. Fallback memulai dari setiap simpul di kluster sendiri, lalu memindahkan simpul selama itu menurunkan jumlah edit k. Hasilnya diverifikasi ulang sebagai cluster graph. Fallback tidak mengubah solver asli.

Isi folder:
- `kode/perbaikan-lokal.py`: fallback itu sendiri.
- `kode/uji_fallback_exact.py` dan `kode/uji_fallback_heuristic.py`: skrip untuk menjalankan ulang uji.
- `hasil/fallback_exact.csv` dan `hasil/fallback_heuristic.csv`: hasil uji.

Menjalankan satu file:

```bash
python3 perbaikan/kode/perbaikan-lokal.py \
  --gr kapoce/instances/heur/heur091.gr \
  --sol hasil/heuristic/solutions/goat/heur091.sol \
  --out /tmp/heur091_baru.sol --time 30
```

Hasil yang tercatat:

| Track | Instance | Valid | Keterangan |
|---|---|---|---|
| Exact | 100 | 100 | Dari 80 instance yang punya acuan optimum: 50 sama, 30 lebih buruk, 0 lebih baik. Rata-rata selisih relatif 0,692%, maksimum 11,905%. 20 instance tanpa acuan (keduanya timeout) tetap mendapat solusi valid. |
| Heuristic | 16 | 16 | Instance yang GOAT tidak hasilkan solusi valid. Rata-rata skor 98,29 (rentang 92,48 sampai 100). |

Keterbatasan:
- Fallback dijalankan sekali dengan urutan acak tetap, tanpa restart.
- Waktu di `fallback_heuristic.csv` juga mencakup pembacaan graf dan penulisan hasil. Empat instance terbesar (heur189, heur195, heur197, heur199) melewati 30 detik karena itu.
- Skor heuristic dihitung terhadap KaPoCE, bukan terhadap nilai optimum.

## Alternatif solusi

Folder `hasil/alternatif_solusi/` berisi skrip konversi dan pembanding hasil, beserta summary:
- `konverter_exact.py`, `konverter_heuristic.py`: mengubah format hasil.
- `pembanding_exact.py`, `pembanding_heuristic.py`, `tambah_perbandingan.py`: membandingkan hasil antar solver atau antar versi.
- `buat_summary_txt.py`: membuat ringkasan teks.
- `summary_pembanding_exact.csv`, `summary_pembanding_heuristic.csv`, `summary_alternatif.txt`: hasil perbandingan.

Untuk cara pemakaian setiap skrip, lihat bagian awal (docstring atau komentar) di file skrip masing-masing.

## Catatan penting

- **Batas waktu tidak sesuai aturan resmi PACE.** Resmi: exact 1800 detik, heuristic 600 detik. Di repo ini dipakai 60 dan 30 detik agar selesai dalam waktu yang wajar. Hasilnya harus dilaporkan dengan batas tersebut.
- **GOAT tidak menerima batas waktu dari luar** dan tidak mencetak solusi saat dihentikan. Karena itu instance yang berat tercatat TIMEOUT atau NO_OUTPUT.
- **Kedua solver berjalan bersamaan**, sehingga waktu tempuh bisa sedikit lebih lama dibanding run tunggal.
- **Skor heuristic dihitung hanya dari dua solver** ini, bukan dari seluruh peserta PACE.
- **Kode di `kapoce/` dan `goat/` sudah dimodifikasi sedikit** agar bisa dibangun dengan GCC 15 (penambahan flag `-include`). Tidak ada perubahan logika algoritma.

## Masalah umum

| Gejala | Solusi |
|---|---|
| `Access Denied` atau `Anubis` saat clone GOAT | Unduh ZIP dari browser dan ekstrak ke folder `goat/exact` dan `goat/heuristic`. |
| `error: uint64_t` saat make | Pastikan flag `-include` ada di perintah build (lihat Langkah 4 dan 5). |
| `Compatibility with CMake < 3.5` | Tambahkan `-DCMAKE_POLICY_VERSION_MINIMUM=3.5`. |
| `pgrep` menampilkan proses lama | `pkill -f bench_`, lalu cek ulang. |

## Sumber

- PACE 2021 Cluster Editing: https://pacechallenge.org/2021/cluster-editing/
- Laporan PACE 2021 (Kellerhals, Koana, Nichterlein, Zschoche), IPEC 2021, LIPIcs Art. 26.
- KaPoCE (Gottesbüren et al.): https://github.com/kittobi1992/cluster_editing
- GOAT (Blažej et al.): https://gitlab.fit.cvut.cz/pace-challenge/2021/goat/exact
EOF
ls -la README.md && wc -l README.md
