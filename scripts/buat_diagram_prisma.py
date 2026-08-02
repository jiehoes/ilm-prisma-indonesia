#!/usr/bin/env python
"""buat_diagram_prisma.py — Diagram alir PRISMA untuk Artikel 1.

Ukuran huruf ditulis dalam POIN lalu
dikonversi lewat Kanvas.px(), lebar teks diukur sebelum digambar, dan baris
yang kepanjangan dibungkus sendiri — sehingga teks tidak pernah luber.

Dua hal ditambahkan di sini dan sebaiknya ikut dipakai pada gambar berikutnya:

1.  esc() — SVG adalah XML, jadi & < > wajib dilolosikan. Tanpa itu LibreOffice
    hanya berkata "source file could not be loaded" tanpa menunjuk letaknya.
2.  Kanvas.ukur() — menghitung tinggi kotak tanpa menggambarnya, supaya dua
    kotak yang bersebelahan dapat disamakan tingginya.

Susunan mengikuti PRISMA 2020: batang alur utama menurun lurus, sedangkan
kotak pengeluaran bercabang ke samping dengan garis putus-putus — bukan
duduk di jalur utama seolah ia tahap tersendiri. Ada DUA jalur paralel
sesuai rancangan Metode Artikel 1: korpus akademik dan korpus kebijakan
(grey literature), yang menyatu pada tahap inklusi.

Angka masih berupa penanda n = … karena penelusuran resmi Scopus dan Web of
Science belum dijalankan. Itu disengaja: kerangkanya dikunci lebih dahulu
agar pencatatan angka mengikuti kerangka, bukan sebaliknya.

Pakai:  python scripts/buat_diagram_prisma.py <folder-keluaran>
"""

import os
import subprocess
import sys
import xml.etree.ElementTree as ET

# Jalur LibreOffice dibaca dari lingkungan agar berkas ini dapat dijalankan
# di luar Windows; nilai bawaannya jalur pemasangan baku Windows.
#   export SOFFICE=/usr/bin/soffice        (Linux)
#   export SOFFICE=/Applications/LibreOffice.app/Contents/MacOS/soffice   (macOS)
SOFFICE = os.environ.get(
    "SOFFICE", r"C:\Program Files\LibreOffice\program\soffice.com")
LEBAR_CETAK_PT = 425.2

TINTA = "#1b1d21"
GARIS = "#5d574c"
ABU = ["#f4f2ee", "#e9e5dd", "#dcd6ca", "#cbc3b3"]
KELUAR = "#f7f2f2"          # kotak pengeluaran, sedikit kemerahan

_SEMPIT = "iljtfrI.,;:'|!()[]-"
_LEBAR = "mwMW—"
_KAPITAL = "ABCDEFGHJKLNOPQRSTUVXYZ"
_ANGKA = "0123456789"


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def em_huruf(c):
    if c in "  ": return 0.26
    if c in _SEMPIT: return 0.30
    if c in _LEBAR: return 0.88
    if c in _KAPITAL: return 0.66
    if c in _ANGKA: return 0.60
    return 0.52


def lebar_em(t, bobot="400"):
    # huruf tebal memakan ruang lebih; tanpa faktor ini judul kapital-tebal
    # lolos dari pemeriksaan lalu terpotong di hasil akhir
    f = 1.06 if bobot in ("600", "700", "bold") else 1.0
    return sum(em_huruf(c) for c in t) * f


def bungkus(teks, maks_em, bobot="400"):
    # dipecah hanya pada spasi biasa, sehingga spasi tak-putus (U+00A0) di
    # dalam "(n = …)" menahan penggalan itu tetap utuh di satu baris
    kata, baris, kini = [w for w in teks.split(" ") if w], [], ""
    for k in kata:
        coba = f"{kini} {k}".strip()
        if kini and lebar_em(coba, bobot) > maks_em:
            baris.append(kini); kini = k
        else:
            kini = coba
    if kini: baris.append(kini)
    return baris


class Kanvas:
    def __init__(self, lebar):
        self.W = lebar
        self.skala = lebar / LEBAR_CETAK_PT
        self.el = []
        self.luber = []

    def px(self, poin):
        return poin * self.skala

    def _susun(self, w, baris, poin, sisi, bobot):
        muat = (w - 2 * sisi) / self.px(poin)
        rapi = []
        for b in baris:
            rapi.extend(bungkus(b, muat, bobot) if lebar_em(b, bobot) > muat else [b])
        return rapi, muat

    def ukur(self, w, baris, poin=11, sisi=24, bobot="400"):
        """Tinggi yang dibutuhkan kotak, tanpa menggambarnya."""
        rapi, _ = self._susun(w, baris, poin, sisi, bobot)
        return len(rapi) * self.px(poin) * 1.26 + self.px(poin) * 0.9

    def kotak(self, x, y, w, h, baris, poin=11, isi="#ffffff", tebal=1.4,
              bobot="400", putus=False, sisi=24, rata="tengah"):
        rapi, muat = self._susun(w, baris, poin, sisi, bobot)
        tb = self.px(poin) * 1.26
        h = max(h, len(rapi) * tb + self.px(poin) * 0.9)
        for b in rapi:
            sisa = lebar_em(b, bobot) * self.px(poin) - (w - 2 * sisi)
            if sisa > 0:
                self.luber.append((b, round(sisa)))

        gaya = f' stroke-dasharray="{self.px(2.2):.1f} {self.px(1.8):.1f}"' if putus else ""
        self.el.append(
            f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="4" '
            f'fill="{isi}" stroke="{GARIS}" stroke-width="{tebal}"{gaya}/>'
        )
        kiri = rata == "kiri"
        y0 = y + h / 2 - (len(rapi) - 1) * tb / 2 + self.px(poin) * 0.34
        for i, b in enumerate(rapi):
            xt = x + sisi if kiri else x + w / 2
            anc = "start" if kiri else "middle"
            self.el.append(
                f'<text x="{xt:.0f}" y="{y0 + i*tb:.0f}" font-size="{self.px(poin):.1f}" '
                f'font-weight="{bobot}" fill="{TINTA}" text-anchor="{anc}">{esc(b)}</text>'
            )
        return h

    def teks(self, x, y, isi, poin=11, bobot="400", warna=None, anchor="middle"):
        self.el.append(
            f'<text x="{x:.0f}" y="{y:.0f}" font-size="{self.px(poin):.1f}" '
            f'font-weight="{bobot}" fill="{warna or TINTA}" text-anchor="{anchor}">{esc(isi)}</text>'
        )

    def alinea(self, x, y, isi, lebar, poin=9.5, bobot="400", warna=None):
        """Teks bebas yang dibungkus sendiri — untuk judul dan catatan kaki."""
        tb = self.px(poin) * 1.3
        for b in bungkus(isi, lebar / self.px(poin), bobot):
            self.teks(x, y, b, poin, bobot, warna)
            y += tb
        return y

    def teks_tegak(self, x, y, isi, poin=11, bobot="600", warna=None):
        # Baseline teks yang diputar jatuh di sisi kanan badan huruf, sehingga
        # menempatkannya tepat di sumbu pita justru membuat tulisan menempel ke
        # tepi kiri. x digeser separuh tinggi huruf agar yang terpusat adalah
        # badan tulisannya, bukan garis alasnya.
        x += self.px(poin) * 0.35
        self.el.append(
            f'<text transform="translate({x:.0f},{y:.0f}) rotate(-90)" '
            f'font-size="{self.px(poin):.1f}" font-weight="{bobot}" '
            f'fill="{warna or GARIS}" text-anchor="middle">{esc(isi)}</text>'
        )

    def panah(self, x1, y1, x2, y2):
        self.el.append(
            f'<path d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}" fill="none" '
            f'stroke="{GARIS}" stroke-width="1.5" marker-end="url(#pn)"/>'
        )

    def siku(self, x1, y1, x2, y2, ym=None):
        # ym dapat ditentukan sendiri agar lengan mendatarnya tidak menembus
        # kotak lain yang kebetulan berada di antara kedua titik
        ym = (y1 + y2) / 2 if ym is None else ym
        self.el.append(
            f'<path d="M{x1:.0f},{y1:.0f} L{x1:.0f},{ym:.0f} L{x2:.0f},{ym:.0f} '
            f'L{x2:.0f},{y2:.0f}" fill="none" stroke="{GARIS}" stroke-width="1.5" '
            f'marker-end="url(#pn)"/>'
        )

    def pita_fase(self, y, tinggi, judul):
        self.el.append(
            f'<rect x="40" y="{y:.0f}" width="52" height="{tinggi:.0f}" rx="4" '
            f'fill="{ABU[1]}" stroke="{GARIS}" stroke-width="1.1"/>'
        )
        self.teks_tegak(66, y + tinggi / 2, judul, 10.5)

    def selesai(self, tinggi, judul):
        m = self.px(3.0)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}" height="{tinggi}" '
            f'viewBox="0 0 {self.W} {tinggi}" '
            f"font-family=\"Calibri,Carlito,'Segoe UI',sans-serif\">\n"
            f"  <title>{esc(judul)}</title>\n"
            f'  <rect width="{self.W}" height="{tinggi}" fill="#ffffff"/>\n'
            f'  <defs><marker id="pn" markerWidth="{m:.1f}" markerHeight="{m:.1f}" '
            f'refX="{m*0.85:.1f}" refY="{m/2:.1f}" orient="auto">'
            f'<path d="M0,0 L{m:.1f},{m/2:.1f} L0,{m:.1f} z" fill="{GARIS}"/></marker></defs>\n'
            + "\n".join(self.el) + "\n</svg>"
        )


LUBER = []

KIRI, KANAN, LEBAR_J = 120, 800, 640
OFS_BATANG = 50                       # letak batang alur, diukur dari tepi kolom
OFS_KELUAR = 120                      # letak kotak pengeluaran, di sisi kanan kolom
LEBAR_K = LEBAR_J - OFS_KELUAR
PUSAT = (KIRI + KANAN + LEBAR_J) / 2
JARAK = 30                            # jarak antar kotak

def N(n):
    """Penanda jumlah. Spasi tak-putus menjaga "(n = 1.234)" tetap utuh
    ketika baris dibungkus, sehingga angkanya tak pernah terpisah dari kurungnya."""
    return f'(n = {n:,d})'.replace(',', '.')


def diagram():
    k = Kanvas(1500)
    bk, bn = KIRI + OFS_BATANG, KANAN + OFS_BATANG      # dua batang alur

    def pasangan(y, isi_kiri, isi_kanan, poin=10.5, warna=ABU[0], rata="kiri",
                 minh=52, bobot="400", tebal=1.4):
        """Satu tahap pada kedua jalur, tingginya disamakan."""
        h = max(minh,
                k.ukur(LEBAR_J, isi_kiri, poin, bobot=bobot),
                k.ukur(LEBAR_J, isi_kanan, poin, bobot=bobot))
        k.kotak(KIRI, y, LEBAR_J, h, isi_kiri, poin, warna, tebal, bobot, rata=rata)
        k.kotak(KANAN, y, LEBAR_J, h, isi_kanan, poin, warna, tebal, bobot, rata=rata)
        return h

    def cabang(y, isi_kiri, isi_kanan, poin=9.5):
        """Kotak pengeluaran di sisi kanan tiap kolom, ditarik dari batang alur."""
        h = max(46,
                k.ukur(LEBAR_K, isi_kiri, poin, sisi=18),
                k.ukur(LEBAR_K, isi_kanan, poin, sisi=18))
        for x, isi in ((KIRI, isi_kiri), (KANAN, isi_kanan)):
            k.kotak(x + OFS_KELUAR, y, LEBAR_K, h, isi, poin, KELUAR,
                    putus=True, sisi=18, rata="kiri")
            k.panah(x + OFS_BATANG, y + h / 2, x + OFS_KELUAR - 4, y + h / 2)
        return h

    def turun(y1, y2):
        """Batang alur menurun pada kedua jalur."""
        k.panah(bk, y1, bk, y2)
        k.panah(bn, y1, bn, y2)

    # ---------------- kepala ----------------
    y = 62
    y = k.alinea(PUSAT, y, "Diagram Alir PRISMA", 1300, 15, "600")
    y = k.alinea(PUSAT, y + 4,
                 "penelusuran definisi pengelolaan lanskap terpadu lintas tataran "
                 "pemerintahan di Indonesia", 1240, 11)
    y += 24

    h = pasangan(y, ["KORPUS AKADEMIK", "artikel telaah sejawat"],
                 ["KORPUS KEBIJAKAN", "dokumen dan grey literature"],
                 11, ABU[2], rata="tengah", minh=46, bobot="600")
    y += h + 22

    # ---------------- 1. IDENTIFIKASI ----------------
    f1 = y
    h = pasangan(y, ["Rekaman teridentifikasi:",
                     f"OpenAlex, delapan string pencarian {N(3303)}",
                     "Scopus dan Web of Science:",
                     "tidak terjangkau tanpa langganan"],
                 ["Dokumen teridentifikasi:",
                  f"repositori lembaga, penelusuran terarah {N(93)}",
                  "CIFOR-ICRAF · EFI · FAO · UNCCD · UNDP",
                  "Bank Dunia · GEF · UN-REDD · GCF Task Force"])
    y += h

    hc = cabang(y + JARAK, [f"Duplikat dibuang {N(934)}"],
                [f"Duplikat dibuang {N(0)}"])
    turun(y, y + JARAK + hc + JARAK)
    y += JARAK + hc
    k.pita_fase(f1, y - f1, "IDENTIFIKASI")
    y += JARAK

    # ---------------- 2. PENYARINGAN ----------------
    f2 = y
    h = pasangan(y, ["Disaring atas judul dan abstrak", N(2369)],
                 ["Disaring atas judul dan sumber terbitan", N(93)],
                 rata="tengah")
    y += h

    hc = cabang(y + JARAK,
                [f"Dikeluarkan {N(1098)}",
                 f"di luar ranah tata kelola lanskap {N(911)}",
                 f"lanskap dalam arti bidang lain {N(187)}"],
                [f"Dikeluarkan {N(49)}",
                 f"terbitan akademik, dinilai di jalur kiri {N(44)}",
                 f"bukan terbitan resmi lembaga {N(5)}"])
    turun(y, y + JARAK + hc + JARAK)
    y += JARAK + hc
    k.pita_fase(f2, y - f2, "PENYARINGAN")
    y += JARAK

    # ---------------- 3. KELAYAKAN ----------------
    f3 = y
    h = pasangan(y, ["Dinilai kelayakannya", N(1271)],
                 ["Dinilai kelayakannya", N(44)], warna=ABU[1], rata="tengah")
    y += h
    y_lanjut = y                      # titik batang diteruskan ke tahap inklusi

    hc = cabang(y + JARAK,
                [f"Dikeluarkan beserta alasannya {N(602)}",
                 f"tidak memuat definisi, indikator, atau tataran {N(307)}",
                 f"tidak memuat rumusan lanskap terpadu {N(189)}",
                 f"teks tak terjangkau {N(106)}"],
                [f"Dikeluarkan beserta alasannya {N(9)}",
                 f"teks tak terjangkau — pengambilan gagal {N(9)}"])
    y += JARAK + hc
    k.pita_fase(f3, y - f3, "KELAYAKAN")

    # ---------------- 4. INKLUSI ----------------
    LEBAR_G = (KANAN + LEBAR_J) - KIRI
    f4 = y + JARAK + 12
    k.siku(bk, y_lanjut, PUSAT - 200, f4, ym=y + 16)
    k.siku(bn, y_lanjut, PUSAT + 200, f4, ym=y + 16)
    y = f4

    h = k.kotak(KIRI, y, LEBAR_G, 58,
                [f"Disertakan dalam sintesis {N(704)}  —  "
                 f"akademik {N(669)} · kebijakan {N(35)}"],
                11.5, ABU[3], tebal=2.2, bobot="600")
    y += h
    k.panah(PUSAT, y, PUSAT, y + JARAK)
    y += JARAK

    h = k.kotak(KIRI, y, LEBAR_G, 72,
                ["Analisis isi — unit analisis: pernyataan definisi",
                 "dikoding terhadap enam dimensi (D1–D6) × empat tataran "
                 "(global · nasional · provinsi · kabupaten)"], 10.5, ABU[1])
    y += h
    k.pita_fase(f4, y - f4, "INKLUSI")
    k.panah(PUSAT, y, PUSAT, y + JARAK)
    y += JARAK

    h = k.kotak(KIRI, y, LEBAR_G, 58,
                ["Matriks dimensi × tataran → sintesis pustaka → pernyataan celah penelitian"],
                11, "#ffffff", tebal=1.8)
    y += h + 46

    # ---------------- catatan kaki ----------------
    y = k.alinea(PUSAT, y,
                 "Kotak bergaris putus-putus adalah pengeluaran, bukan tahap alur. "
                 "Penelusuran dijalankan 2 Agustus 2026.", 1380, 9)
    y = k.alinea(PUSAT, y + 6,
                 "Penyaringan dan penilaian kelayakan memakai aturan kata kunci yang "
                 "dapat diulang, atas judul, abstrak, dan metadata; penilaian teks "
                 "penuh serta pemeriksaan oleh penilai kedua belum dijalankan.",
                 1380, 9)
    y = k.alinea(PUSAT, y + 6,
                 "Disusun mengikuti panduan pelaporan PRISMA 2020 (Page et al., 2021).",
                 1380, 9)

    global LUBER
    LUBER = k.luber
    return k.selesai(int(y + 24), "Diagram alir PRISMA")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    nama = "Diagram_PRISMA_Artikel1"
    svg = diagram()

    # SVG adalah XML. Bila tidak sah, LibreOffice hanya berkata "source file
    # could not be loaded" tanpa menunjuk letaknya — jadi diperiksa di sini.
    try:
        ET.fromstring(svg)
    except ET.ParseError as e:
        raise SystemExit(f"GAGAL: SVG tidak sah sebagai XML — {e}")

    open(os.path.join(out, nama + ".svg"), "w", encoding="utf-8", newline="\n").write(svg)
    lebar = int(svg.split('width="')[1].split('"')[0])
    tinggi = int(svg.split('height="')[1].split('"')[0])
    print(f"SVG  {nama}.svg  ({lebar}x{tinggi} — cetak 15,0 x {15*tinggi/lebar:.1f} cm)")

    subprocess.run([SOFFICE, "--headless",
                    "-env:UserInstallation=file:///C:/temp/lo-profil-gambar",
                    "--convert-to", "png:writer_png_Export", "--outdir", out,
                    os.path.join(out, nama + ".svg")], capture_output=True)
    p = os.path.join(out, nama + ".png")
    print(f"PNG  {nama}.png  {os.path.getsize(p)//1024} KB" if os.path.exists(p) else "PNG GAGAL")

    if LUBER:
        print("\nPERINGATAN — baris yang melebihi kotaknya:")
        for t, s in LUBER:
            print(f'   +{s} px  "{t}"')
    else:
        print("\nSemua teks muat di dalam kotaknya.")


if __name__ == "__main__":
    main()
