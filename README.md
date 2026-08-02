# Tinjauan Sistematis dan Uji Kebaruan — Pengelolaan Lanskap Terpadu (ILM) di Indonesia

Kode program dan data penelusuran di balik satu artikel konseptual: **bagaimana
rumusan definisi pengelolaan lanskap terpadu berubah bentuk ketika menuruni
jenjang pemerintahan — global, nasional, provinsi, kabupaten — di dalam satu
negara.**

Seluruh angka yang dilaporkan artikel itu dihasilkan oleh berkas di repositori
ini. Tidak ada langkah manual yang tersembunyi di antaranya: penelusuran,
penyaringan, penghitungan, sampai penggambaran diagram alir dikerjakan kode yang
alur logikanya ditetapkan di muka, sehingga siapa pun dapat menjalankannya ulang
atas data yang sama dan memperoleh angka yang sama.

---

## Mengapa repositori ini ada

Tinjauan sistematis lazim dilaporkan sebagai angka jadi — sekian rekaman
teridentifikasi, sekian dikeluarkan, sekian disertakan — tanpa cara bagi pembaca
untuk memeriksa bagaimana angka itu terbentuk. Padahal justru di situlah letak
sebagian besar keputusan yang menentukan hasilnya.

Repositori ini menempuh jalan sebaliknya. Aturan penyaringan ditulis sebagai
kode yang dapat dibaca, bukan diuraikan sebagai prosa yang harus dipercaya.
Setiap rekaman yang dikeluarkan punya alasan yang tercatat. Kalau Anda tidak
setuju dengan sebuah aturan, Anda dapat mengubahnya dan melihat sendiri
seberapa jauh angkanya bergeser.

## Yang perlu diluruskan lebih dahulu: PRISMA bukan uji kebaruan

Kekeliruan ini berulang cukup sering sehingga perlu dinyatakan di muka.

**PRISMA 2020 adalah pedoman PELAPORAN, bukan metode pengujian.** Ia menjamin
korpusnya sahih dan bebas bias seleksi — bahwa yang masuk memang layak masuk dan
yang keluar punya alasan. Ia tidak, dan tidak pernah dimaksudkan untuk, menilai
apakah sebuah gagasan baru.

Kebaruan diuji dua tahap sesudahnya:

| Tahap | Yang dikerjakan | Keluaran |
|---|---|---|
| **1. Proses PRISMA** | Penelusuran, penyaringan, penilaian kelayakan, inklusi | Korpus yang sahih, relevan, dan dapat ditelusuri ulang |
| **2. Sintesis pustaka** | Membaca korpus: mencari pola yang disepakati, ketidaksamaan hasil, kelemahan mendasar | Pola, kontradiksi, dan kelemahan kajian terdahulu |
| **3. Uji kebaruan** | Menunjukkan apa yang belum dikerjakan siapa pun | Pernyataan celah penelitian dan kontribusi |

Klaim kebaruan yang kuat disusun sebagai **syarat yang harus dipenuhi
serentak**, bukan sebagai pernyataan ketiadaan yang luas. "Belum ada yang
meneliti X" hampir selalu dapat dipatahkan satu contoh tandingan; "belum ada
yang mengerjakan A dan B dan C sekaligus" dapat dipertahankan.

---

## Isi repositori

```
scripts/
  telusur_literatur.py        Penelusuran OpenAlex — delapan string, dedup, unduh
  saring_korpus.py            Penyaringan dua korpus sampai tahap inklusi
  sebaran_korpus.py           Sebaran wilayah kajian & tataran pemerintahan
  siapkan_data_uji_novelty.py Merangkum keluaran menjadi CSV & JSON ringan
  buat_diagram_prisma.py      Diagram alir PRISMA 2020 — memuat kelas Kanvas,
                              perakit SVG berukuran cetak
  buat_bagan_uji_novelty.py   Bagan tiga tahap: PRISMA → sintesis → uji kebaruan

data/
  korpus_akademik_openalex.csv   2.369 rekaman unik setelah dedup, dengan abstrak
  disertakan_akademik.csv          669 karya yang disertakan, dengan abstrak
  korpus_akademik_ringkas.csv      669 karya tanpa abstrak, ringan untuk spreadsheet
  daftar_93_sumber_kebijakan.csv    93 dokumen kebijakan yang teridentifikasi
  disertakan_kebijakan.csv          35 dokumen kebijakan yang disertakan
  ringkasan_prisma.json         Angka tiap tahap, alasan pengeluaran, delapan string

contoh-keluaran/
  Diagram_PRISMA_Artikel1.svg/.png   Hasil buat_diagram_prisma.py
```

## Menjalankannya

Python 3.11 atau lebih baru. **Tanpa pustaka pihak ketiga** — seluruhnya
memakai pustaka baku Python, jadi tidak ada `pip install` sama sekali.

```bash
# 1. Periksa besaran tiap string sebelum mengunduh apa pun
python scripts/telusur_literatur.py hitung

# 2. Unduh, buang duplikat, simpan
python scripts/telusur_literatur.py unduh <folder-kerja>

# 3. Saring dua korpus sampai tahap inklusi
python scripts/saring_korpus.py <folder-kerja>

# 4. Gambar diagram alir PRISMA
python scripts/buat_diagram_prisma.py <folder-keluaran>

# 5. Hitung sebaran wilayah kajian dan tataran pemerintahan
#    (tanpa argumen ia mencari data/disertakan_akademik.csv sendiri)
python scripts/sebaran_korpus.py
```

Dua hal yang dapat diatur lewat lingkungan:

```bash
# OpenAlex mempersilakan pemakai menyebutkan surelnya untuk masuk "polite pool",
# antrean terpisah yang lebih lapang. Tanpa ini penelusuran tetap berjalan,
# hanya lebih lambat.
export OPENALEX_MAILTO="anda@contoh.ac.id"

# Diagram dirakit sebagai SVG lalu dijadikan PNG lewat LibreOffice headless.
# Bawaannya jalur pemasangan Windows; ubah bila Anda memakai sistem lain.
export SOFFICE=/usr/bin/soffice
```

Berkas SVG dihasilkan tanpa LibreOffice; yang membutuhkannya hanya konversi ke
PNG. Bila LibreOffice tidak ada, SVG-nya tetap terbentuk.

---

## Hasil penelusuran

Dijalankan **2 Agustus 2026** di OpenAlex. Penyaring bawaan pangkalan data:
jenis terbitan artikel atau tinjauan, bahasa Inggris atau Indonesia, medan
pencarian judul dan abstrak.

### Delapan string pencarian

Satu blok konsep inti dipasangkan dengan tujuh blok pembatas, dijalankan sebagai
delapan string terpisah supaya jumlah rekaman tiap blok dapat dilaporkan
sendiri-sendiri.

> **Blok inti** — `"integrated landscape management" OR "integrated landscape
> approach" OR "landscape approach" OR "landscape governance" OR "jurisdictional
> approach"`

| String | Rekaman |
|---|---:|
| S1 inti | 2.370 |
| S2 tinjauan sistematis | 81 |
| S3 definisi dan konsep | 225 |
| S4 lintas tataran | 74 |
| S5 indikator | 263 |
| S6 Indonesia | 88 |
| S7 kabupaten dan subnasional | 142 |
| S8 yurisdiksi dan keberlanjutan | 60 |

String selengkapnya ada di `data/ringkasan_prisma.json` dan di
`scripts/telusur_literatur.py`.

### Alur PRISMA

| Tahap | Akademik | Kebijakan |
|---|---:|---:|
| Teridentifikasi | 3.303 | 93 |
| Duplikat dibuang | 934 | — |
| **Setelah dedup** | **2.369** | **93** |
| Keluar pada penyaringan judul-abstrak | 1.098 | 49 |
| Dinilai kelayakannya | 1.271 | 44 |
| Keluar pada penilaian kelayakan | 602 | 9 |
| **Disertakan** | **669** | **35** |

Seluruhnya **704 karya dan dokumen**.

### Alasan pengeluaran, tercatat satu per satu

**Korpus akademik — penyaringan judul-abstrak (1.098)**

| Alasan | Jumlah |
|---|---:|
| Tidak relevan — di luar ranah tata kelola lanskap | 911 |
| Tidak relevan — lanskap dalam arti bidang lain | 187 |

**Korpus akademik — penilaian kelayakan (602)**

| Alasan | Jumlah |
|---|---:|
| Tidak memuat definisi, indikator, maupun tataran | 307 |
| Tidak memuat rumusan pengelolaan lanskap terpadu | 189 |
| Teks tak terjangkau — abstrak tidak tersedia | 106 |

**Korpus kebijakan (58)**

| Alasan | Jumlah |
|---|---:|
| Terbitan akademik — dinilai pada korpus akademik | 44 |
| Teks tak terjangkau — pengambilan berkas gagal | 9 |
| Bukan dokumen kebijakan — paparan, ensiklopedia, laman umum | 4 |
| Bukan dokumen kebijakan — sumber tak teridentifikasi | 1 |

### Sebaran wilayah kajian dan tataran pemerintahan

Diturunkan dari **judul dan abstrak** 669 karya yang disertakan, memakai aturan
kata kunci berbatas kata (`sebaran_korpus.py`). Yang terukur adalah
**penyebutan**, bukan kedalaman pembahasan — karya yang meneliti satu kabupaten
secara mendalam tetapi tidak menyebut kata "district" pada abstraknya tidak
terhitung. Satu karya dapat menyebut beberapa wilayah maupun tataran sekaligus,
jadi angkanya **tidak saling meniadakan** dan tidak berjumlah 669.

| Wilayah kajian | Karya | % |
|---|---:|---:|
| Eropa | 115 | 17,2 |
| Afrika | 66 | 9,9 |
| Asia Timur & Selatan | 62 | 9,3 |
| Amerika Utara | 52 | 7,8 |
| Indonesia | 49 | 7,3 |
| Amerika Latin | 38 | 5,7 |
| Australia & Pasifik | 28 | 4,2 |
| Asia Tenggara selain Indonesia | 21 | 3,1 |
| *tanpa wilayah tertentu* | 295 | 44,1 |

| Tataran pemerintahan | Karya | % |
|---|---:|---:|
| Global / internasional | 179 | 26,8 |
| Nasional | 107 | 16,0 |
| Kabupaten / pemerintahan lokal | 99 | 14,8 |
| Provinsi / subnasional menengah | 46 | 6,9 |
| *tanpa penyebutan tataran* | 337 | 50,4 |

Yang paling menentukan bukan kedua tabel itu melainkan berapa tataran yang
disebut satu karya **sekaligus**:

| Tataran yang disebut sekaligus | Karya | % |
|---|---:|---:|
| tidak satu pun | 337 | 50,4 |
| satu tataran | 250 | 37,4 |
| dua tataran | 67 | 10,0 |
| tiga tataran | 13 | 1,9 |
| keempat tataran | 2 | 0,3 |

Hanya **12 persen** karya berbicara pada dua tataran atau lebih, dan **2 persen**
pada tiga atau lebih. Kepustakaan ini hampir seluruhnya berbicara di dalam satu
tataran — keterhubungan antar-tataran jarang menjadi ruang bicara sejak dari
kepustakaan akademiknya, dan itulah celah yang hendak diisi.

---

## Dua keputusan rancangan yang perlu dinyatakan

### Dua korpus, disaring terpisah, dikoding sama

Rumusan operasional pengelolaan lanskap terpadu sebagian besar justru hidup di
dokumen kebijakan dan pedoman lembaga, bukan di artikel jurnal. Karena itu
penelusuran dijalankan atas **dua korpus**: akademik dan kebijakan (*grey
literature*). Keduanya disaring dengan kriteria yang berbeda — yang akademik
dinilai dari telaah sejawat, yang kebijakan dari kewenangan penerbitnya — lalu
dianalisis dengan kerangka koding yang sama.

Mencampur keduanya dalam satu saringan akan salah pada kedua arah sekaligus:
dokumen kebijakan tersingkir karena tak punya telaah sejawat, dan artikel jurnal
lolos karena penerbitnya kebetulan lembaga besar.

### OpenAlex, bukan Scopus atau Web of Science

Keduanya menuntut langganan yang tidak tersedia. Penelusuran karena itu
dijalankan di OpenAlex, pangkalan data terbuka yang mengindeks lebih dari 250
juta karya, termasuk hampir seluruh yang terindeks Scopus maupun Web of Science.

Ini bukan pengganti yang lebih lemah: cakupan OpenAlex justru lebih luas. Yang
hilang adalah penyaringan mutu bawaan seperti kuartil jurnal dan CiteScore —
**bukan cakupannya**. Keadaan ini dilaporkan apa adanya, bukan disamarkan.

---

## Batas yang harus dibaca sebelum memakai angkanya

**Penyaringan dikerjakan aturan kata kunci, bukan dua penilai manusia yang
bekerja bebas satu sama lain.** Konsekuensinya berjalan dua arah dan keduanya
nyata.

Keunggulannya: setiap keputusan dapat ditelusuri dan diulang persis, dan tidak
ada rekaman yang terlewat karena kelelahan pembaca. Kelemahannya: aturan tidak
menimbang konteks sebagaimana pembaca manusia, dan penilaian teks penuh yang
sesungguhnya belum dijalankan — penyaringan tahap kedua bersandar pada abstrak
dan metadata.

Tiga hal memperkecil akibatnya:

1. **Aturannya sengaja disusun longgar.** Lebih baik meloloskan karya yang tak
   relevan daripada membuang yang relevan, sebab yang lolos masih akan dibaca
   pada tahap koding. Syarat frasa inti karena itu ditempatkan pada tahap
   kelayakan, bukan pada penyaringan judul-abstrak.

2. **Kekeliruan yang tersisa tidak setara akibatnya.** Karya tak relevan yang
   lolos akan gugur saat dibaca, tanpa membekas pada temuan. Karya relevan yang
   telanjur dibuang tidak akan kembali. Rancangannya dicondongkan pada
   kekeliruan yang masih dapat dipulihkan.

3. **Arah bias yang tersisa dapat diperkirakan.** Aturan penyaringan
   mensyaratkan kosakata tata kelola, sehingga korpus cenderung menyimpan karya
   yang memang sudah berbicara dalam istilah kebijakan. Kecenderungan itu
   semestinya membuat artikulasi tampak lebih kuat daripada keadaan sebenarnya —
   sedangkan temuan artikelnya justru sebaliknya. Bias itu bekerja melawan
   temuan, bukan menghasilkannya.

Selain itu: korpus sangat didominasi terbitan berbahasa Inggris (hanya satu
karya berbahasa Indonesia lolos penyaringan), dan korpus kebijakan dihimpun
lewat penelusuran terarah atas repositori lembaga, bukan pencarian berbasis
string yang sistematis — sehingga masih mungkin ada dokumen resmi yang belum
terjangkau, terutama terbitan pemerintah daerah yang tidak daring.

---

## Catatan tentang cara kerja kodenya

Beberapa hal yang mungkin berguna bila Anda hendak memakai ulang kodenya.

**Pola penyaringan ditulis sebagai daftar Python, bukan satu string bertanda
`re.X`.** Mode verbose membuang spasi *di dalam* pola, sehingga frasa seperti
`integrated landscape management` tidak akan pernah cocok. Jebakan ini sempat
menghasilkan angka yang keliru sebelum ketahuan.

**Ukuran huruf pada diagram dihitung dari lebar cetak, bukan ditebak dalam
piksel.** Dengan lebar cetak 15 cm = 425,2 pt, `px(poin) = poin × lebar / 425,2`.
Teks yang disebut berukuran 9 pt benar-benar tercetak 9 pt.

**Perakit SVG mengukur lebar teks sebelum menggambar** dan melaporkan baris yang
luber dari kotaknya, alih-alih membiarkannya terpotong diam-diam.

---

## Lisensi

Kode di `scripts/` — **MIT**, lihat [LICENSE](LICENSE).

Data di `data/` berasal dari **OpenAlex**, yang menerbitkan seluruh datanya
sebagai **CC0**. Metadata dan abstrak pada berkas CSV bersumber dari sana.
Daftar dokumen kebijakan memuat tautan ke terbitan lembaga masing-masing; hak
atas dokumennya ada pada penerbitnya, dan yang dibagikan di sini hanya
metadatanya.

## Sitasi

Naskah artikelnya masih dalam persiapan dan akan melewati penelaahan sejawat,
sehingga repositori ini dirujuk atas nama akunnya lebih dahulu:

> jiehoes. (2026). *Tinjauan sistematis dan uji kebaruan pengelolaan lanskap
> terpadu di Indonesia: kode dan data penelusuran* \[Repositori kode\].
> https://github.com/jiehoes/ilm-prisma-indonesia

Rujukan akan diperbarui menjadi sitasi artikelnya begitu naskah terbit.
