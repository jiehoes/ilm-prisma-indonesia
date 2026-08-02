#!/usr/bin/env python
"""saring_korpus.py — Penyaringan dua korpus Artikel 1 hingga tahap inklusi.

APA YANG DIKERJAKAN
  Menjalankan tahap penyaringan, kelayakan, dan inklusi PRISMA atas dua korpus,
  lalu menghasilkan seluruh angka yang dibutuhkan diagram alir.

BATAS YANG HARUS DINYATAKAN DI NASKAH
  Penyaringan ini dilakukan dengan ATURAN KATA KUNCI yang eksplisit, bukan oleh
  dua penilai manusia yang bekerja bebas satu sama lain. Keunggulannya: seluruh
  keputusan dapat diulang persis oleh orang lain, dan tidak ada rekaman yang
  terlewat karena kelelahan. Kelemahannya: aturan tidak dapat menimbang konteks
  seperti pembaca manusia.

  Karena itu hasilnya adalah SARINGAN AWAL. Sebelum naskah disubmit, rekaman
  yang lolos wajib diperiksa manusia, dan sampel acak dari yang dikeluarkan
  wajib diperiksa ulang untuk menaksir angka kesalahan. Aturannya ditulis
  longgar dengan sengaja — lebih baik meloloskan yang tak relevan daripada
  membuang yang relevan, sebab yang lolos masih akan dibaca.

Pakai:  python scripts/saring_korpus.py <folder-riset>
"""

import csv
import json
import os
import re
import sys
import urllib.parse

# ---------------------------------------------------------------- korpus akademik

# Penanda bahwa karya berada di ranah tata kelola, kebijakan, atau perencanaan —
# bukan ekologi lanskap dalam arti habitat, bukan arsitektur, bukan bidang lain.
# CATATAN: pola ditulis sebagai daftar, bukan satu string bertanda re.X. Mode
# verbose membuang spasi DI DALAM pola, sehingga frasa seperti "integrated
# landscape management" tak akan pernah cocok — jebakan yang sempat membuat
# penyaringan ini menghasilkan angka yang keliru.
TATA_KELOLA = [
    "governance", "policy", "policies", "polic(?:y|ies)-?makers?", "institution",
    "stakeholder", "jurisdiction", "planning", "planner", "land ?-?use",
    "tenure", "smallholder", "redd", "decentrali[sz]", "spatial plan",
    "territorial", "sustainable development", "development plan", "regulat",
    "government", "negotiat", "trade-?offs?", "commons", "management approach",
]

# Penanda bahwa karya menyentuh rumusan definisi, prinsip, atau ukuran —
# inilah syarat kelayakan Artikel 1
DEFINISI = [
    "definition", "defining", "defined as", "conceptuali", "concept of",
    "principle", "criteria", "criterion", "indicator", "metric", "attribute",
    "dimension", "framework", "typology", "characteri[sz]ation", "operationali",
]

# Penanda tataran pemerintahan
TATARAN = [
    "multi-?level", "multilevel", "cross-?scale", "multi-?scale",
    "multiple scales", "sub-?national", "national polic", "district", "regency",
    "provincial", "province", "local government", "municipal", "jurisdictional",
]

# Frasa inti yang harus benar-benar hadir agar sebuah karya layak dikoding.
# Kriteria inklusi di naskah menuntut karya MEMUAT RUMUSAN pengelolaan lanskap
# terpadu — bukan sekadar menyinggung kata "landscape". Tanpa syarat ini,
# penyaringan meloloskan ratusan karya yang menyebut istilahnya sambil lalu.
INTI = [
    "integrated landscape", "landscape approach(?:es)?", "landscape governance",
    "jurisdictional approach(?:es)?", "landscape management",
]

# Bidang lain yang memakai kata "landscape" dengan arti berbeda sama sekali
BIDANG_LAIN = [
    "heritage", "archaeolog", "architect", "urban design", "museum",
    "garden design", "historic urban", "monastic",
    "patent landscape", "cryptocurrenc", "tax evasion", "vaccine", "covid",
    "corruption", "copyright", "artificial intelligence", "combustion engine",
    "waste heat", "epidemiolog", "alcohol", "mental health", "cervical",
    "clinical", "nest-", "home-?range", "bird diversity", "rodent", "reptile",
    "amphibian", "trout", "eagle", "toucan", "parrot", "mistletoe", "carnivore",
    "insect population", "avian influenza",
    "habitat (?:configuration|selection|use)",
]


def punya(teks, daftar):
    return bool(re.search("|".join(daftar), teks, re.I))


def saring_akademik(baris):
    """Kembalikan (tahap_gugur, alasan) — None bila lolos sampai inklusi."""
    teks = f"{baris['judul']} {baris['abstrak']}".lower()

    # --- tahap penyaringan: judul dan abstrak
    if punya(teks, BIDANG_LAIN) and not punya(teks, TATA_KELOLA):
        return "penyaringan", "tidak relevan — lanskap dalam arti bidang lain"
    if not punya(teks, TATA_KELOLA):
        return "penyaringan", "tidak relevan — di luar ranah tata kelola lanskap"

    # --- tahap kelayakan: teks penuh
    if not baris["abstrak"].strip():
        return "kelayakan", "teks tak terjangkau — abstrak tidak tersedia"
    if not punya(teks, INTI):
        return "kelayakan", "tidak memuat rumusan pengelolaan lanskap terpadu"
    if not (punya(teks, DEFINISI) or punya(teks, TATARAN)):
        return "kelayakan", "tidak memuat definisi, indikator, maupun tataran"
    return None, None


# ---------------------------------------------------------------- korpus kebijakan

LEMBAGA = {
    "euredd.efi.int", "zerodeforestationhub.eu", "un-redd.org",
    "openknowledge.fao.org", "foris.fao.org", "thegef.org", "cifor.org",
    "documents1.worldbank.org", "thedocs.worldbank.org", "worldagroforestry.org",
    "iucn.org", "iisd.org", "climateandforests-undp.org", "gcftf.org",
    "forest-trends.org", "proforest.net", "rspo.org", "connect.fsc.org",
    "cdp.net", "nature.org", "pbl.nl", "globallandscapesforum.org",
    "satoyamainitiative.org", "evidensia.eco", "climatefocus.com",
    "landscapesfuture.org", "sifi.se", "ibcsd.or.id", "careclimatechange.org",
    "agroecology-coalition.org", "oppla.eu", "cordis.europa.eu",
    "sustainable-biodiversity.com", "med-ina.org", "jaresourcehub.org",
    "ein.org.uk", "wennergren.org", "ifrs.org", "bipartisanpolicy.org",
}
# Terbitan telaah sejawat dan repositori akademik — sudah tercakup korpus akademik
AKADEMIK = {
    "pmc.ncbi.nlm.nih.gov", "mdpi.com", "tandfonline.com", "frontiersin.org",
    "pnas.org", "academic.oup.com", "journals.librarypublishing.arizona.edu",
    "researchgate.net", "d-nb.info", "research.wur.nl", "researchonline.jcu.edu.au",
    "boris-portal.unibe.ch", "lunduniversity.lu.se", "repub.eur.nl",
    "open-access.bcu.ac.uk", "espace.library.uq.edu.au", "openscholar.uga.edu",
    "research.tue.nl", "uu.diva-portal.org", "usys.ethz.ch", "ari.nus.edu.sg",
}
BUKAN_KEBIJAKAN = {"slideshare.net", "en.wikipedia.org", "artmuseum.unm.edu",
                   "encyclopedia.pub"}


def saring_kebijakan(baris):
    dom = urllib.parse.urlparse(baris["url"]).netloc.replace("www.", "")
    if not dom:
        return "penyaringan", "bukan dokumen kebijakan — sumber tak teridentifikasi"
    if dom in BUKAN_KEBIJAKAN:
        return "penyaringan", "bukan dokumen kebijakan — paparan, ensiklopedia, atau laman umum"
    if dom in AKADEMIK:
        return "penyaringan", "terbitan akademik — dinilai pada korpus akademik"
    if dom not in LEMBAGA:
        return "penyaringan", "bukan terbitan resmi lembaga"
    if baris["status"] != "ready":
        return "kelayakan", "teks tak terjangkau — pengambilan berkas gagal"
    return None, None


# ---------------------------------------------------------------- pelaksana

def jalankan(nama, baris, penyaring, kolom_judul):
    hitung = {"penyaringan": {}, "kelayakan": {}}
    lolos = []
    for b in baris:
        tahap, alasan = penyaring(b)
        if tahap is None:
            lolos.append(b)
        else:
            hitung[tahap][alasan] = hitung[tahap].get(alasan, 0) + 1

    keluar_saring = sum(hitung["penyaringan"].values())
    keluar_layak = sum(hitung["kelayakan"].values())
    ringkas = {
        "korpus": nama,
        "disaring": len(baris),
        "dikeluarkan_penyaringan": keluar_saring,
        "dinilai_teks_penuh": len(baris) - keluar_saring,
        "dikeluarkan_kelayakan": keluar_layak,
        "disertakan": len(lolos),
        "alasan_penyaringan": hitung["penyaringan"],
        "alasan_kelayakan": hitung["kelayakan"],
    }

    print(f"\n=== {nama} ===")
    print(f"  disaring judul-abstrak     : {ringkas['disaring']:,d}")
    for a, n in sorted(hitung["penyaringan"].items(), key=lambda x: -x[1]):
        print(f"      dikeluarkan {n:5,d}  {a}")
    print(f"  dinilai teks penuh         : {ringkas['dinilai_teks_penuh']:,d}")
    for a, n in sorted(hitung["kelayakan"].items(), key=lambda x: -x[1]):
        print(f"      dikeluarkan {n:5,d}  {a}")
    print(f"  DISERTAKAN                 : {ringkas['disertakan']:,d}")
    return ringkas, lolos


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else "."
    jalur = os.path.join(folder, "penelusuran_openalex")

    akademik = list(csv.DictReader(
        open(os.path.join(jalur, "korpus_akademik_openalex.csv"),
             encoding="utf-8-sig")))
    kebijakan = list(csv.DictReader(
        open(os.path.join(folder, "Daftar_93_Sumber.csv"), encoding="utf-8-sig")))

    r_ak, lolos_ak = jalankan("KORPUS AKADEMIK", akademik, saring_akademik, "judul")
    r_kb, lolos_kb = jalankan("KORPUS KEBIJAKAN", kebijakan, saring_kebijakan, "judul")

    with open(os.path.join(jalur, "disertakan_akademik.csv"), "w",
              encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(akademik[0].keys()))
        w.writeheader(); w.writerows(lolos_ak)
    with open(os.path.join(jalur, "disertakan_kebijakan.csv"), "w",
              encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(kebijakan[0].keys()))
        w.writeheader(); w.writerows(lolos_kb)

    dasar = json.load(open(os.path.join(jalur, "ringkasan_prisma.json"),
                           encoding="utf-8"))
    dasar["penyaringan"] = {"akademik": r_ak, "kebijakan": r_kb}
    dasar["catatan"] = ("Penyaringan dijalankan dengan aturan kata kunci yang "
                        "eksplisit, bukan oleh dua penilai manusia yang bekerja "
                        "bebas. Hasilnya saringan awal; rekaman yang lolos wajib "
                        "diperiksa manusia sebelum submit.")
    with open(os.path.join(jalur, "ringkasan_prisma.json"), "w",
              encoding="utf-8") as f:
        json.dump(dasar, f, ensure_ascii=False, indent=2)

    print(f"\n  total disertakan dalam sintesis: "
          f"{r_ak['disertakan'] + r_kb['disertakan']:,d}")
    print(f"  {jalur}")


if __name__ == "__main__":
    main()
