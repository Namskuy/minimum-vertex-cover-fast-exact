# FUNNEL — Minimum Vertex Cover: Fast Exact Graph Kernel

Slug: `u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd`
Pot $2 top 3, gratis, deadline 2026-12-18T01:00Z.
Scoring: pass semua hidden test (10 test, cap 1.9 dtk/test), lalu CPU
terkecil menang. N <= 40, batch <= 64 graf, edge bisa duplikat/bolak-balik.

## Antigravity

TIDAK ADA verdict Antigravity. Kuota `agy` habis (429 RESOURCE_EXHAUSTED
sejak 2026-12-08, reset ~15 Des); parent sudah tes satu kali dan
mendapat 429, jadi Builder tidak memanggil `agy` lagi. Strategi dinilai
langsung terhadap RULES.txt + LESSONS.md + WINNER-PATTERNS.md (skim
bagian solver) + research-memory solver sejenis (mst-blitz, tiny-lis,
tiny-rle, tiny-maze-shortest-path). Gemini browser / GLM-Dahl tidak
dipakai (pensiun).

## Twist orisinal (satu)

**Kernel-first complement MCQ**: kernelisasi daun/segitiga (deg <= 1,
dan deg-2 yang tetangganya bertetangga) + split komponen dijalankan
SEBELUM search, lalu core yang tersisa diselesaikan sebagai maximum
clique di graf komplemen dengan bound pewarnaan greedy Tomita
(bitset colour classes) dan incumbent greedy min-degree. Satu solver
core untuk semua densitas — tanpa dispatch densitas. Di batch
planted/bipartite/forest kernel menghapus hampir semua graf sebelum
search; di graf sparse-regular sampai near-complete bound pewarnaan
komplemen tetap kuat di kedua ujung densitas.

## Dimensi mengalahkan versi kemarin / referensi: KECEPATAN (craft)

RULES.txt memberi timing referensi di mesin tes (M4): MIS branch
max-degree+leaf <= 0.05 dtk/test, B&B clique-cover <= 0.04, max-clique
komplemen <= 0.04, VC search <= 0.08, set-based <= 0.30. Di mesin ini
(Python 3.12, batch sintetis 64 graf meniru kategori hidden, best-of-7
interleaved, solve-only termasuk bangun bitmask):

| varian | total 8 batch |
|---|---|
| ref MIS recursion (gaya referensi) | ~780-885 ms |
| B&B incumbent + clique-cover bound + tri | ~600-700 ms |
| MCQ komplemen saja | ~296-394 ms |
| **kernel + MCQ (final)** | **~199-210 ms** |

Per kategori (final, seed 1/3): regular3-13 34-40 ms, medium 35-36,
sparse 45, dense 12-13, planted 18-19, bip-forest 3.5-3.9,
symmetric 29-33, traps 21-23. End-to-end `main.py` (parse + startup
Python termasuk, best-of-7, run final): sparse 72.8 ms, medium 67.9,
regular 64.2, symmetric 60.9, planted 52.5, traps 51.9, dense 50.9,
format-duplikat 38.6, bip-forest 32.7 (run sebelumnya di mesin lebih
sibuk: terberat 113.8 ms) — semua jauh di bawah cap 1.9 dtk (grader
~4.2x lebih lambat menurut RULES, tetap < 0.5 dtk batch terberat).

Ditolak di bench (jujur): dispatch densitas MCQ/B&B (misdispatch +
overhead), relabel derajat sebelum MCQ (biaya relabel kalah),
incumbent degree-order dan tanpa incumbent (kalah total), buffer
order/colours dipakai ulang (snapshot copy meniadakan gain),
incumbent local-search (1,2)-swap (overhead > gain pruning),
kernel tanpa aturan segitiga (kalah di sparse seed lain).

## Kebenaran exact (evidence)

- Contoh kit: ex1-brief, ex2-edges, p1-practice — 3/3 byte-identical
  lawan reference, dua run byte-identical (md5 sama), exit 0,
  dijalankan `python3 -P -s` dengan MAKEFUN_INPUT_DIR/OUTPUT_DIR
  temp. p1-practice wall ~0.067 dtk termasuk startup (cap 1.9).
  Python lokal 3.12.3 (grader 3.13; kode hanya memakai fitur <= 3.10,
  int.bit_count).
- Harness varian: 3568 cek, 0 salah — 400 graf kecil vs brute-force
  subset-DP, struktur vs oracle, 24 graf kategori vs oracle VC-branch
  independen (8 graf oracle timeout 3 dtk, dilewati dan dicatat;
  graf-graf itu tetap cocok antar 8 varian formulasi berbeda),
  nilai diketahui Kneser/Petersen/cube/Paley17/Mycielski/complete/
  multipartite.
- Diferensial main.py: 1789 cek, 0 salah — 800 graf kecil vs
  brute-force dengan edge duplikat/bolak-balik disuntikkan, nilai
  diketahui (K(8,2)=21, K(7,2)=15, Petersen=6, 5-cube=16,
  Paley17=14, Paley29=25, Paley37=33, Mycielski M5=12, K40=39,
  K39=38, K20,20=20, 13x3-partite=36, komplemen matching=38,
  circulant=35, graf kosong=0, satu edge di 40 vertex=1), dan
  2 seed x 8 kategori batch penuh vs formulasi referensi independen.
- Jebakan RULES yang dijaga: duplikat edge (bitmask), vertex >= 32
  (int Python tak terbatas), graf tanpa edge -> 0, komponen kecil
  banyak (split + kernel), jawaban s.d. 39, prune hanya bila
  depth+colour <= best (branch yang menang tepat 1 tidak diprune),
  deg-2 hanya diambil bila tetangga bertetangga (bukan semua deg-2).

Test script di luar repo: `../test_solver.py` (varian + generator +
oracle) dan `../test_e2e.py` (diferensial + bench end-to-end).
Tidak ada output generator yang di-commit; main.py/README/FUNNEL
diauthor langsung dan direvisi hasil benchmark.
