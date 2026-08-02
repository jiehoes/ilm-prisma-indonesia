#!/usr/bin/env python
"""sebaran_korpus.py — Sebaran wilayah kajian dan tataran pemerintahan.

APA YANG DIKERJAKAN
  Menghitung dua sebaran atas korpus akademik yang disertakan: wilayah kajian
  yang disebut tiap karya, dan tataran pemerintahan yang disinggungnya. Angka
  yang dihasilkan skrip inilah yang dilaporkan pada bagian gambaran korpus.

APA YANG DIUKUR — DAN APA YANG TIDAK
  Yang dibaca hanya JUDUL DAN ABSTRAK, bukan teks penuh. Karena itu yang
  terukur adalah PENYEBUTAN, bukan kedalaman pembahasan: karya yang meneliti
  satu kabupaten secara mendalam tetapi tidak menyebut kata "district" pada
  abstraknya tidak akan terhitung. Batas ini dinyatakan pula di naskah, dan
  angkanya tidak boleh dibaca seolah-olah menghitung fokus kajian.

  Hitungannya TIDAK saling meniadakan. Satu karya dapat menyebut beberapa
  wilayah sekaligus dan beberapa tataran sekaligus, sehingga jumlah seluruh
  kelompok melampaui jumlah karya. Justru tumpang tindih itulah yang menarik
  pada sebaran tataran: berapa karya yang berbicara pada lebih dari satu
  tataran sekaligus.

CATATAN POLA
  Pola ditulis sebagai daftar Python, bukan satu string bertanda re.X. Mode
  verbose membuang spasi DI DALAM pola sehingga frasa berspasi seperti
  "local government" tak akan pernah cocok — jebakan yang sama sudah pernah
  menghasilkan angka keliru pada saring_korpus.py.

  Batas kata dipakai di hampir semua pola. Tanpa itu "national" akan ikut
  tercocokkan oleh "international", dan kedua tataran yang justru hendak
  dibedakan menjadi satu.

Pakai:  python scripts/sebaran_korpus.py [berkas-csv]
"""

import csv
import os
import re
import sys
from collections import Counter

# Kandidat lokasi berkas korpus: tata letak repositori lebih dahulu, lalu tata
# letak folder kerja. Keduanya disebut supaya skrip dapat dijalankan apa adanya
# di kedua tempat tanpa argumen.
BAWAAN = [
    os.path.join("data", "disertakan_akademik.csv"),
    os.path.join("penelusuran_openalex", "disertakan_akademik.csv"),
]

WILAYAH = {
    "Indonesia": [r"indonesia\w*", r"kalimantan", r"sumatra", r"sumatera", r"\bjava\b",
                  r"javanese", r"sulawesi", r"\bpapua\b", r"borneo", r"jambi",
                  r"aceh", r"\bbali\b", r"lombok"],
    "Asia Tenggara lain": [r"vietnam", r"thailand", r"philippin", r"malaysia",
                           r"myanmar", r"\blaos?\b", r"cambodia", r"mekong",
                           r"southeast asia\w*"],
    "Afrika": [r"africa\w*", r"zambia", r"ghana", r"ethiopia", r"kenya", r"tanzania",
               r"uganda", r"nigeria", r"burkina", r"cameroon", r"malawi",
               r"mozambique", r"rwanda", r"madagascar", r"congo", r"sahel"],
    "Amerika Latin": [r"brazil\w*", r"\bperu\b", r"colombia", r"mexic\w+", r"ecuador",
                      r"bolivia", r"amazon\w*", r"latin america\w*", r"costa rica",
                      r"guatemala", r"argentin\w+", r"chile"],
    "Eropa": [r"\beurope\w*\b", r"netherlands", r"\bdutch\b", r"germany", r"\bspain\b",
              r"\bitaly\b", r"\bfrance\b", r"sweden", r"finland", r"\bnorway\b",
              r"\buk\b", r"united kingdom", r"scotland", r"switzerland", r"portugal"],
    "Amerika Utara": [r"united states", r"\busa\b", r"\bu\.s\.\b", r"canada",
                      r"california", r"oregon"],
    "Asia Timur & Selatan": [r"\bchina\b", r"chinese", r"\bindia\b", r"nepal",
                             r"bangladesh", r"\bjapan\b", r"sri lanka", r"pakistan"],
    "Australia & Pasifik": [r"australia\w*", r"new zealand", r"pacific island\w*",
                            r"melanesia", r"fiji"],
}

# Empat tataran yang dikaji artikel. "(?<!inter)" menahan "international" agar
# tidak terhitung sebagai tataran nasional.
TATARAN = {
    "global / internasional": [r"\bglobal\w*\b", r"\binternational\w*\b",
                               r"transnational", r"\bunfccc\b", r"\bsdgs?\b",
                               r"united nations"],
    "nasional": [r"(?<!inter)\bnational\b", r"(?<!inter)\bnationally\b",
                 r"national polic\w+", r"national government", r"country-level"],
    "provinsi / subnasional menengah": [r"\bprovinc\w+\b", r"\bstate-level\b",
                                        r"\bregional government\b", r"\bprefectur\w+\b"],
    "kabupaten / lokal": [r"\bdistrict\w*\b", r"\bregenc\w+\b", r"\bmunicipal\w*\b",
                          r"\blocal government\b", r"\bcounty\b", r"\bkabupaten\b",
                          r"\bcommune\b"],
}


def cocok(teks, pola):
    return any(re.search(p, teks) for p in pola)


def cari_berkas(argv):
    if len(argv) > 1:
        if not os.path.isfile(argv[1]):
            raise SystemExit(f"GAGAL: berkas tidak ditemukan — {argv[1]}")
        return argv[1]
    for j in BAWAAN:
        if os.path.isfile(j):
            return j
    raise SystemExit(
        "GAGAL: berkas korpus tidak ditemukan. Sebutkan jalurnya sebagai argumen,\n"
        "       atau jalankan dari folder yang memuat " + " atau ".join(BAWAAN))


def main():
    jalan = cari_berkas(sys.argv)
    baris = list(csv.DictReader(open(jalan, encoding="utf-8-sig")))
    n = len(baris)
    if not n:
        raise SystemExit(f"GAGAL: {jalan} kosong.")

    w, t, banyak = Counter(), Counter(), Counter()
    tanpa_w = tanpa_t = 0
    for r in baris:
        teks = f"{r['judul']} {r['abstrak']}".lower()
        kena_w = [k for k, p in WILAYAH.items() if cocok(teks, p)]
        kena_t = [k for k, p in TATARAN.items() if cocok(teks, p)]
        for k in kena_w:
            w[k] += 1
        for k in kena_t:
            t[k] += 1
        tanpa_w += not kena_w
        tanpa_t += not kena_t
        banyak[len(kena_t)] += 1

    pct = lambda x: f"{x / n * 100:5.1f}%"
    print(f"{jalan} — {n} karya\n")

    print("SEBARAN WILAYAH KAJIAN (tidak saling meniadakan)")
    for k, v in w.most_common():
        print(f"  {k:32} {v:4d}  {pct(v)}")
    print(f"  {'tanpa wilayah tertentu':32} {tanpa_w:4d}  {pct(tanpa_w)}\n")

    print("SEBARAN TATARAN PEMERINTAHAN (tidak saling meniadakan)")
    for k in TATARAN:
        print(f"  {k:32} {t[k]:4d}  {pct(t[k])}")
    print(f"  {'tanpa penyebutan tataran':32} {tanpa_t:4d}  {pct(tanpa_t)}\n")

    print("BERAPA TATARAN YANG DISEBUT SATU KARYA SEKALIGUS")
    for k in sorted(banyak):
        print(f"  {k} tataran {banyak[k]:26d}  {pct(banyak[k])}")
    for amb in (2, 3):
        j = sum(v for k, v in banyak.items() if k >= amb)
        print(f"  menyebut {amb} tataran atau lebih {j:15d}  {pct(j)}")


if __name__ == "__main__":
    main()
