# Library Management System

Aplikasi berbasis web ini adalah project sistem perpustakaan digital yang kami kembangkan untuk mempermudah pengelolaan katalog item, pendaftaran member,
proses pinjam-kembali, hingga perhitungan denda otomatis untuk keterlambatan. Project ini dibangun dengan mengimplementasikan konsep dasar Object-Oriented
Programming (OOP).

## Anggota Tim

| Nama                 | NIM      | Peran                                           |
| -------------------- | -------- | ----------------------------------------------- |
| Fajar Ananda         | 24210231 | Project Lead & Database Architect               |
| Syaichul Alsadjada   | 24210209 | Backend Developer (Controllers & Auth)          |
| M Dumairi            | 24210208 | Frontend Developer (UI/UX & Templates)          |
| Muammar Anri Pratama | 24210204 | QA Engineer (Testing & Debugging)               |
| Rahmad Ramadhan      | 24210206 | Technical Writer (Documentation & Deliverables) |

## Fitur Utama

- Katalog Multi-Item: Mendukung manajemen untuk Buku, Jurnal, dan Tesis lengkap dengan fitur pencarian dan filter (kategori/penulis).
- Manajemen Akun: Sistem registrasi dan login yang memisahkan hak akses antara Admin dan Member (terbagi lagi menjadi Regular & Premium).
- Sirkulasi Cerdas: Proses peminjaman dan pengembalian dengan penentuan tenggat waktu (due date) yang otomatis menyesuaikan dengan jenis item yang dipinjam.
- Sistem Denda Otomatis: Deteksi keterlambatan (overdue) secara real-time beserta perhitungan denda yang tarifnya disesuaikan dengan tipe item.
- Penerapan Polymorphism: Aturan batas maksimal pinjaman dibedakan secara dinamis antara tipe Regular Member dan Premium Member.

## Konsep OOP yang Diterapkan

| Konsep        | Implementasi pada Kode                                                                                                          |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Inheritance   | `LibraryItem` diturunkan ke `Book`, `Journal`, `Thesis`; `Member` diturunkan ke `RegularMember`, `PremiumMember`.               |
| Encapsulation | Password di-hash dan di-private-kan via property setter; Fungsi `set_title()` dilengkapi dengan validasi input.                 |
| Polymorphism  | Fungsi `get_borrow_duration()`, `get_late_fee_per_day()`, dan `get_max_borrow_limit()` di-override pada masing-masing subclass. |

## Tech Stack

- Backend: Python 3.x, Flask (Arsitektur MVC via Flask Blueprints)
- Database: SQLite dengan SQLAlchemy ORM
- Frontend: Jinja2 Templates, HTML/CSS, Bootstrap
- Auth: Flask-Login (Manajemen sesi & Autentikasi)

## Struktur Folder

```text
library_structure/
├── app/
│   ├── models/          # Berisi OOP classes & definisi model SQLAlchemy
│   ├── controllers/     # Berisi file routing Blueprint Flask (Logic)
│   ├── templates/       # Berisi file tampilan Jinja2 / HTML (View)
│   └── static/          # Aset statis seperti CSS kustom, JS, dan gambar
├── docs/                # Folder dokumentasi (ERD & Screenshot)
├── config.py            # Konfigurasi environment aplikasi
├── run.py               # Entry point untuk menjalankan aplikasi
├── seed.py              # Script untuk memasukkan data dummy ke database
└── requirements.txt     # Daftar dependencies/library Python
```

## Cara Menjalankan

```bash
# 1. Buat virtual environment
python -m venv myenv
myenv\Scripts\activate        # Windows
source myenv/bin/activate     # Mac/Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy env file
cp .env.example .env

# 4. Isi database dengan data dummy (opsional, untuk demo)
python seed.py

# 5. Jalankan aplikasi
python run.py
```

Aplikasi dapat diakses melalui browser di alamat: http://127.0.0.1:5000

## Akun Demo (setelah `python seed.py`)

| Role           | Email               | Password       |
| -------------- | ------------------- | -------------- |
| Admin          | admin@gmail.com     | adminkelompok2 |
| Regular Member | reza@gmail.com      | reza1234       |
| Regular Member | syarfiya@gmail.com  | syarfiya1234   |
| Regular Member | haikal@gmail.com    | haikal1234     |
| Regular Member | azizi@gmail.com     | azizi1234      |
| Regular Member | budi@gmail.com      | budi1234       |
| Premium Member | fajar@gmail.com     | fajar1234      |
| Premium Member | alsadjada@gmail.com | alsadjada1234  |
| Premium Member | muammar@gmail.com   | muammar1234    |
| Premium Member | dumairi@gmail.com   | dumairi1234    |
| Premium Member | rahmad@gmail.com    | rahmad1234     |

## Entity-Relationship Diagram

<img src="docs/TabelERD.png" width="45%">

## Screenshot

<img src="docs/ScreenshotWeb1.png" width="45%">
<img src="docs/ScreenshotWeb2.png" width="45%">
<img src="docs/ScreenshotWeb3.png" width="45%">
<img src="docs/ScreenshotWeb4.png" width="45%">
<img src="docs/ScreenshotWeb5.png" width="45%">
