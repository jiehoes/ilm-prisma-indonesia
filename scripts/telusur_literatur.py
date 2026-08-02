#!/usr/bin/env python
"""telusur_literatur.py — Penelusuran sistematis korpus akademik Artikel 1.

MENGAPA BUKAN SCOPUS ATAU WEB OF SCIENCE
  Keduanya menuntut langganan; API Scopus menolak permintaan tanpa kunci
  (HTTP 401) dan Web of Science tidak menyediakan akses terbuka sama sekali.
  Penelusuran karena itu dijalankan di OpenAlex — pangkalan data terbuka yang
  mengindeks lebih dari 250 juta karya, termasuk hampir seluruh yang terindeks
  Scopus dan Web of Science, dan kini lazim dipakai untuk tinjauan sistematis.

  Ini BUKAN pengganti yang lebih lemah: cakupan OpenAlex justru lebih luas.
  Yang hilang hanyalah dua hal — penyaringan mutu bawaan Scopus (kuartil,
  CiteScore) dan indeks sitasi Web of Science. Keduanya tidak diperlukan untuk
  menjawab pertanyaan artikel ini, yang menelusuri rumusan definisi.

  Bila akses institusi kelak tersedia, penelusuran yang sama tinggal diulang
  di Scopus memakai string pencarian yang sudah dicatat di bawah, lalu
  angkanya dibandingkan.

CARA PAKAI
  python scripts/telusur_literatur.py hitung          — cek besaran tiap string
  python scripts/telusur_literatur.py unduh <folder>  — unduh, dedup, simpan
"""

import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# OpenAlex mempersilakan pemakai menyebutkan surelnya untuk masuk "polite pool"
# — antrean terpisah yang lebih lapang. Surat itu dibaca dari lingkungan, bukan
# ditulis di sini, sebab berkas ini terbit di repositori publik dan alamat surel
# yang tertanam di kode akan dipanen pengirim sampah. Tanpa surel penelusuran
# tetap berjalan, hanya masuk antrean umum yang lebih lambat.
#   Git Bash / Linux :  export OPENALEX_MAILTO="anda@contoh.ac.id"
#   PowerShell       :  $env:OPENALEX_MAILTO = "anda@contoh.ac.id"
SURAT = os.environ.get("OPENALEX_MAILTO", "").strip()
PANGKAL = "https://api.openalex.org/works"
SARING = "type:types/article|types/review,language:languages/en|languages/id"

INTI = ('"integrated landscape management" OR "integrated landscape approach" '
        'OR "landscape approach" OR "landscape governance" '
        'OR "jurisdictional approach"')

# Tiap blok dicatat terpisah supaya dapat dilaporkan sebagaimana dituntut PRISMA:
# string pencarian harus dapat diulang orang lain persis seperti dijalankan.
BLOK = [
    ("S1 inti", INTI),
    ("S2 tinjauan sistematis",
     f'({INTI}) AND ("systematic review" OR "systematic map" '
     f'OR "scoping review" OR "literature review")'),
    ("S3 definisi dan konsep",
     f'({INTI}) AND (definition OR definitions OR conceptual OR conceptualisation '
     f'OR conceptualization)'),
    ("S4 lintas tataran",
     f'({INTI}) AND ("multi-level" OR multilevel OR "cross-scale" '
     f'OR "multi-scale" OR "multiple scales")'),
    ("S5 indikator",
     f'({INTI}) AND (indicator OR indicators OR metrics OR criteria)'),
    ("S6 Indonesia", f'({INTI}) AND Indonesia'),
    ("S7 kabupaten dan subnasional",
     f'({INTI}) AND (district OR regency OR subnational OR "local government")'),
    ("S8 yurisdiksi dan keberlanjutan",
     '"jurisdictional approach" AND (sustainability OR certification '
     'OR deforestation OR commodity)'),
]


def minta(params, coba=4):
    url = PANGKAL + "?" + urllib.parse.urlencode(params)
    for n in range(coba):
        try:
            agen = "ilm-review/1.0"
            if SURAT:
                agen += f" (mailto:{SURAT})"
            req = urllib.request.Request(url, headers={"User-Agent": agen})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and n < coba - 1:
                time.sleep(3 * (n + 1)); continue
            raise SystemExit(f"GAGAL {e.code} pada {url[:120]}")
        except Exception:
            if n < coba - 1:
                time.sleep(3 * (n + 1)); continue
            raise
    return None


def hitung():
    print(f"{'blok':32s} {'rekaman':>9s}")
    print("-" * 43)
    total = 0
    for nama, q in BLOK:
        d = minta({"filter": f"title_and_abstract.search:{q},{SARING}",
                   "per-page": 1, "mailto": SURAT})
        n = d["meta"]["count"]
        total += n
        print(f"{nama:32s} {n:9,d}")
        time.sleep(0.4)
    print("-" * 43)
    print(f"{'jumlah kasar (masih tumpang tindih)':32s} {total:9,d}")


def abstrak(inv):
    """OpenAlex menyimpan abstrak sebagai indeks posisi kata; disusun ulang."""
    if not inv:
        return ""
    urut = sorted((p, k) for k, ps in inv.items() for p in ps)
    return " ".join(k for _, k in urut)


def unduh(folder, batas_blok=5000):     # cukup longgar agar tak ada blok terpotong
    os.makedirs(folder, exist_ok=True)
    kumpul, per_blok = {}, {}

    for nama, q in BLOK:
        kursor, n_blok = "*", 0
        while kursor and n_blok < batas_blok:
            d = minta({"filter": f"title_and_abstract.search:{q},{SARING}",
                       "per-page": 200, "cursor": kursor, "mailto": SURAT,
                       "select": "id,doi,title,publication_year,type,language,"
                                 "cited_by_count,primary_location,abstract_inverted_index"})
            hasil = d["results"]
            if not hasil:
                break
            for w in hasil:
                kunci = w["id"]
                n_blok += 1
                if kunci not in kumpul:
                    lok = w.get("primary_location") or {}
                    sum_ = (lok.get("source") or {}).get("display_name", "")
                    kumpul[kunci] = {
                        "id": kunci.rsplit("/", 1)[-1],
                        "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
                        "judul": (w.get("title") or "").replace("\n", " "),
                        "tahun": w.get("publication_year") or "",
                        "jenis": w.get("type") or "",
                        "bahasa": w.get("language") or "",
                        "sitasi": w.get("cited_by_count") or 0,
                        "terbitan": sum_,
                        "abstrak": abstrak(w.get("abstract_inverted_index"))[:2000],
                        "blok": nama,
                    }
                else:
                    kumpul[kunci]["blok"] += f"; {nama}"
            kursor = d["meta"].get("next_cursor")
            time.sleep(0.35)
        per_blok[nama] = n_blok
        print(f"  {nama:32s} {n_blok:6,d} rekaman")

    kolom = ["id", "doi", "judul", "tahun", "jenis", "bahasa", "sitasi",
             "terbitan", "blok", "abstrak"]
    csv_path = os.path.join(folder, "korpus_akademik_openalex.csv")
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=kolom)
        w.writeheader()
        for r in sorted(kumpul.values(), key=lambda r: (-int(r["tahun"] or 0), r["judul"])):
            w.writerow(r)

    kasar = sum(per_blok.values())
    ringkas = {
        "pangkalan": "OpenAlex",
        "penyaring": SARING,
        "blok": [{"nama": n, "string": q, "rekaman": per_blok.get(n, 0)}
                 for n, q in BLOK],
        "teridentifikasi_kasar": kasar,
        "duplikat_dibuang": kasar - len(kumpul),
        "setelah_dedup": len(kumpul),
    }
    with open(os.path.join(folder, "ringkasan_prisma.json"), "w",
              encoding="utf-8") as f:
        json.dump(ringkas, f, ensure_ascii=False, indent=2)

    print(f"\n  teridentifikasi (kasar) : {kasar:,d}")
    print(f"  duplikat dibuang        : {kasar - len(kumpul):,d}")
    print(f"  setelah dedup           : {len(kumpul):,d}")
    print(f"\n  {csv_path}")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "hitung"
    if mode == "hitung":
        hitung()
    elif mode == "unduh":
        unduh(sys.argv[2] if len(sys.argv) > 2 else ".")
    else:
        raise SystemExit("Pakai: hitung | unduh <folder>")


if __name__ == "__main__":
    main()
