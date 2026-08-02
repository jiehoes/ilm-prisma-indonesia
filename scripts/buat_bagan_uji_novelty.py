#!/usr/bin/env python
"""buat_bagan_uji_novelty.py — Bagan tiga tahap dari korpus menuju klaim novelti.

Menjawab satu salah kaham yang berulang: PRISMA kerap disebut "alat uji
novelty", padahal ia pedoman PELAPORAN. PRISMA menjamin korpusnya sahih dan
bebas bias seleksi; novelti baru diuji dua tahap sesudahnya. Bagan ini
memisahkan ketiganya secara tegas dan mencantumkan keluaran masing-masing.

Kelas Kanvas dipakai ulang dari buat_diagram_prisma.py — bukan disalin —
sehingga ukuran huruf berbasis poin, pengukur lebar, pembungkus otomatis, dan
pelaporan baris yang luber semuanya berlaku sama.

Pakai:  python scripts/buat_bagan_uji_novelty.py <folder-keluaran>
"""

import os
import subprocess
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from buat_diagram_prisma import ABU, GARIS, SOFFICE, TINTA, Kanvas

KIRI, LEBAR = 120, 1260
PUSAT = KIRI + LEBAR / 2
JARAK = 34

TAHAP = [
    ("TAHAP 1 · PROSES PRISMA",
     "pedoman pelaporan, bukan metodologi",
     ["identifikasi · penyaringan · kelayakan · inklusi",
      "menjamin proses pencarian transparan dan bebas bias seleksi"],
     "Keluaran: korpus yang sahih dan dapat ditelusuri ulang",
     "704 karya dan dokumen (akademik 669 · kebijakan 35)"),
    ("TAHAP 2 · SINTESIS PUSTAKA",
     "membaca korpus, bukan sekadar mendaftarnya",
     ["compare · contrast · criticize · synthesize · summarize",
      "mencari pola, pertentangan, kelemahan, dan gabungan gagasan"],
     "Keluaran: pola, kontradiksi, dan kelemahan kajian terdahulu",
     "81 tinjauan sistematis + 74 kajian lintas skala ditelaah judul demi judul"),
    ("TAHAP 3 · UJI NOVELTY",
     "menunjuk apa yang belum dikerjakan siapa pun",
     ["celah · kontradiksi yang belum terselesaikan · wilayah belum terjamah",
      "klaim disusun sebagai syarat yang harus dipenuhi sekaligus"],
     "Keluaran: pernyataan celah penelitian dan kontribusi",
     "tiga syarat serentak — belum dipenuhi satu pun kajian terdahulu"),
]

BANDING = [
    ("Aspek", "PRISMA", "Uji novelty"),
    ("Fungsi", "menjamin transparansi pencarian",
     "menemukan celah penelitian"),
    ("Keluaran", "diagram alir beserta angkanya",
     "pernyataan celah dan kontribusi"),
    ("Kedudukan", "pengumpulan data sekunder",
     "analisis atas data sekunder itu"),
]


def bagan():
    k = Kanvas(1500)

    y = 62
    y = k.alinea(PUSAT, y, "Dari Korpus Menuju Klaim Novelti", 1300, 15, "600")
    y = k.alinea(PUSAT, y + 4,
                 "tiga tahap yang kerap disamakan padahal berbeda kedudukan",
                 1240, 11)
    y += 26

    for i, (judul, anak, isi, keluaran, angka) in enumerate(TAHAP):
        h = k.kotak(KIRI, y, LEBAR, 46, [judul, anak], 11.5, ABU[2],
                    bobot="600", rata="tengah")
        y += h
        h = k.kotak(KIRI, y, LEBAR, 60, isi, 10.5, ABU[0], rata="tengah")
        y += h
        h = k.kotak(KIRI + 60, y, LEBAR - 120, 46,
                    [keluaran, angka], 10, "#ffffff", tebal=1.6, rata="tengah")
        y += h
        if i < len(TAHAP) - 1:
            k.panah(PUSAT, y, PUSAT, y + JARAK)
            y += JARAK

    y += 78
    y = k.alinea(PUSAT, y, "Pembedaan yang menentukan", 1300, 12, "600")
    y += 10

    # tabel pembanding tiga kolom
    lk = [300, 480, 480]
    x0 = PUSAT - sum(lk) / 2
    for r, baris in enumerate(BANDING):
        tinggi = 0
        for c, sel in enumerate(baris):
            tinggi = max(tinggi, k.ukur(lk[c], [sel], 10.5, sisi=18,
                                        bobot="600" if r == 0 else "400"))
        x = x0
        for c, sel in enumerate(baris):
            k.kotak(x, y, lk[c], tinggi, [sel], 10.5,
                    ABU[2] if r == 0 else "#ffffff",
                    bobot="600" if r == 0 else "400",
                    rata="tengah" if c == 0 or r == 0 else "kiri", sisi=18)
            x += lk[c]
        y += tinggi

    y += 40
    y = k.alinea(PUSAT, y,
                 "PRISMA memberi fondasi data agar klaim novelti tidak bersandar "
                 "pada literatur yang terlewat.", 1380, 9.5)
    y = k.alinea(PUSAT, y + 6,
                 "Angka pada bagan berasal dari penelusuran 2 Agustus 2026 "
                 "(OpenAlex dan repositori lembaga).", 1380, 9.5)

    return k.selesai(int(y + 24), "Bagan proses uji novelti"), k.luber


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    nama = "Bagan_Proses_Uji_Novelty"
    svg, luber = bagan()

    try:
        ET.fromstring(svg)
    except ET.ParseError as e:
        raise SystemExit(f"GAGAL: SVG tidak sah — {e}")

    open(os.path.join(out, nama + ".svg"), "w", encoding="utf-8",
         newline="\n").write(svg)
    lebar = int(svg.split('width="')[1].split('"')[0])
    tinggi = int(svg.split('height="')[1].split('"')[0])
    print(f"SVG  {nama}.svg  ({lebar}x{tinggi} — cetak 15,0 x {15*tinggi/lebar:.1f} cm)")

    subprocess.run([SOFFICE, "--headless",
                    "-env:UserInstallation=file:///C:/temp/lo-profil-gambar",
                    "--convert-to", "png:writer_png_Export", "--outdir", out,
                    os.path.join(out, nama + ".svg")], capture_output=True)
    p = os.path.join(out, nama + ".png")
    print(f"PNG  {nama}.png  {os.path.getsize(p)//1024} KB" if os.path.exists(p)
          else "PNG GAGAL")

    if luber:
        print("\nPERINGATAN — baris yang melebihi kotaknya:")
        for t, s in luber:
            print(f'   +{s} px  "{t}"')
    else:
        print("\nSemua teks muat di dalam kotaknya.")


if __name__ == "__main__":
    main()
