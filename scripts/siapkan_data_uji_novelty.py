#!/usr/bin/env python
"""siapkan_data_uji_novelty.py — Keluarkan data penelusuran untuk halaman situs.

Berkas kerja terlalu berat untuk situs: korpus akademik lengkap 3,1 MB dan
daftar yang disertakan 1,1 MB, sebagian besarnya abstrak. Halaman uji novelty
hanya perlu metadata untuk ditabelkan dan diunduh, jadi abstrak dibuang.

Menghasilkan tiga berkas di data-riset/:
  korpus_akademik.csv    669 baris tanpa abstrak — dapat dibuka di spreadsheet
  korpus_kebijakan.csv    35 baris
  uji_novelty.json       angka tiap tahap, alasan pengeluaran, string pencarian,
                         dan enam rujukan pembanding — sumber data halaman

Pakai:  python scripts/siapkan_data_uji_novelty.py
"""

import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RISET = os.path.join(os.path.dirname(ROOT), "Riset_Artikel1")
ASAL = os.path.join(RISET, "penelusuran_openalex")
TUJUAN = os.path.join(ROOT, "data-riset")

KOLOM_AKADEMIK = ["penulis", "judul", "tahun", "terbitan", "jenis", "bahasa",
                  "sitasi", "doi", "blok"]

RUJUKAN = [
    {"penulis": "Waeber, P. O., Carmenta, R., Estrada-Carmona, N., et al.",
     "tahun": 2023, "judul": "Structuring the complexity of integrated landscape "
     "approaches into selectable, scalable, and measurable attributes",
     "terbitan": "Environmental Science & Policy, 147, 67–77",
     "doi": "10.1016/j.envsci.2023.06.003",
     "dikerjakan": "Menurunkan prinsip menjadi tujuh kualifier dengan indikator luaran.",
     "berhenti": "Unit analisisnya inisiatif, bukan yurisdiksi; kasusnya lintas negara."},
    {"penulis": "Anandi, C. A. M., Ros-Tonen, M. A. F., Reed, J., & Sunderland, T.",
     "tahun": 2025, "judul": "Indicators to assess viable entry points for "
     "implementing landscape approaches",
     "terbitan": "Ecology and Society, 30(4)",
     "doi": "10.5751/es-16490-300437",
     "dikerjakan": "Tinjauan sistematis menghasilkan seperangkat indikator.",
     "berhenti": "Menilai kelayakan titik masuk inisiatif, bukan jenjang pemerintahan."},
    {"penulis": "Uetake, T., Yamazaki, M., Kabaya, K., Yiu, E., & Hashimoto, S.",
     "tahun": 2021, "judul": "How are the integrated landscape approaches "
     "implemented in natural environment policy in Japan?",
     "terbitan": "Landscape Research Japan Online, 14, 73–84",
     "doi": "10.5632/jilaonline.14.73",
     "dikerjakan": "Menelaah penerapan konsep dalam kebijakan satu negara.",
     "berhenti": "Berhenti pada tataran nasional; tidak menurun ke daerah."},
    {"penulis": "Robinson, L. W., Ontiri, E., Alemu, T., & Moiko, S. S.",
     "tahun": 2017, "judul": "Transcending landscapes: Working across scales and "
     "levels in pastoralist rangeland governance",
     "terbitan": "Environmental Management, 60(2), 185–199",
     "doi": "10.1007/s00267-017-0870-z",
     "dikerjakan": "Menelusuri interaksi lintas skala dan lintas level.",
     "berhenti": "Objeknya aktor dan kewenangan, bukan rumusan definisi."},
    {"penulis": "Rodríguez-Ward, D., Larson, A. M., & Gordillo Ruesta, H.",
     "tahun": 2018, "judul": "Top-down, bottom-up and sideways: The multilayered "
     "complexities of multi-level actors shaping forest governance and REDD+ "
     "arrangements in Madre de Dios, Peru",
     "terbitan": "Environmental Management, 62(1), 98–116",
     "doi": "10.1007/s00267-017-0982-5",
     "dikerjakan": "Memetakan aktor multitingkat pada satu yurisdiksi subnasional.",
     "berhenti": "Objeknya aktor dan kewenangan, bukan rumusan definisi."},
    {"penulis": "Gonçalves, C., & Pinho, P.",
     "tahun": 2022, "judul": "In search of coastal landscape governance: A review "
     "of its conceptualisation, operationalisation and research needs",
     "terbitan": "Sustainability Science, 17(5), 2093–2111",
     "doi": "10.1007/s11625-022-01147-6",
     "dikerjakan": "Menelaah konseptualisasi dan operasionalisasi tata kelola lanskap.",
     "berhenti": "Domainnya pesisir, bukan jenjang pemerintahan darat."},
]

SYARAT = [
    {"syarat": "Satu negara sebagai kasus",
     "dipenuhi": "Uetake et al. (2021) — Jepang"},
    {"syarat": "Menuruni seluruh jenjang pemerintahan hingga tataran yang "
     "mengikat dokumen anggaran", "dipenuhi": "belum ada"},
    {"syarat": "Rumusan definisi sebagai unit analisis, bukan aktor atau proyek",
     "dipenuhi": "belum ada"},
]


def ringkas(asal, tujuan, kolom=None, urut=None):
    baris = list(csv.DictReader(open(asal, encoding="utf-8-sig")))
    if urut:
        baris.sort(key=urut)
    kolom = kolom or list(baris[0].keys())
    with open(tujuan, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=kolom, extrasaction="ignore")
        w.writeheader()
        w.writerows(baris)
    return len(baris), os.path.getsize(tujuan)


def main():
    os.makedirs(TUJUAN, exist_ok=True)

    # Diurutkan menurut jumlah sitasi menurun: karya yang paling berpengaruh
    # tampil lebih dulu, sehingga tabel langsung berguna dibaca. Urutan bawaan
    # menurut tahun justru menempatkan karya paling baru — dan paling belum
    # teruji — di puncak.
    n_ak, b_ak = ringkas(os.path.join(ASAL, "disertakan_akademik.csv"),
                         os.path.join(TUJUAN, "korpus_akademik.csv"),
                         KOLOM_AKADEMIK,
                         urut=lambda r: -int(r["sitasi"] or 0))
    n_kb, b_kb = ringkas(os.path.join(ASAL, "disertakan_kebijakan.csv"),
                         os.path.join(TUJUAN, "korpus_kebijakan.csv"))
    print(f"  korpus_akademik.csv   {n_ak:>4d} baris  {b_ak//1024:>4d} KB")
    print(f"  korpus_kebijakan.csv  {n_kb:>4d} baris  {b_kb//1024:>4d} KB")

    dasar = json.load(open(os.path.join(ASAL, "ringkasan_prisma.json"),
                           encoding="utf-8"))
    dasar["tanggal"] = "2026-08-02"
    dasar["rujukan_pembanding"] = RUJUKAN
    dasar["syarat_novelti"] = SYARAT
    dasar["telaah_manual"] = {"tinjauan_sistematis": 81, "lintas_skala": 74,
                              "abstrak_dibaca": 6}
    p = os.path.join(TUJUAN, "uji_novelty.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(dasar, f, ensure_ascii=False, indent=2)
    print(f"  uji_novelty.json            {os.path.getsize(p)//1024:>4d} KB")


if __name__ == "__main__":
    main()
