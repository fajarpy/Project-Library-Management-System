from app import create_app
from app.extensions import db
from app.models import Book, Journal, Thesis, Member, RegularMember, PremiumMember

app = create_app()

with app.app_context():
    db.create_all()

    # Member data: (full_name, email, password, tipe, role)
    members_data = [
        ("Admin",                 "admin@gmail.com",     "adminkelompok2",  "premium", "admin"),
        ("Reza Fahlevi",          "reza@gmail.com",      "reza1234",        "regular", "member"),
        ("Syarfiya",              "syarfiya@gmail.com",  "syarfiya1234",    "regular", "member"),
        ("Haikal Akbar",          "haikal@gmail.com",    "haikal1234",      "regular", "member"),
        ("Muhammad Azizi",        "azizi@gmail.com",     "azizi1234",       "regular", "member"),
        ("Budi Irawan",           "budi@gmail.com",      "budi1234",        "regular", "member"),
        ("Fajar Ananda",          "fajar@gmail.com",     "fajar1234",       "premium", "member"),
        ("Muammar Anri Pratama",  "muammar@gmail.com",   "muammar1234",     "premium", "member"),
        ("Syaichul Alsadjada",    "alsadjada@gmail.com", "alsadjada1234",   "premium", "member"),
        ("M Dumairi",             "dumairi@gmail.com",   "dumairi1234",     "premium", "member"),
        ("Rahmad Ramadhan",       "rahmad@gmail.com",    "rahmad1234",      "premium", "member"),
    ]

    for full_name, email, password, tipe, role in members_data:
        if not Member.query.filter_by(email=email).first():
            if tipe == "premium":
                m = PremiumMember(full_name=full_name, email=email, role=role)
            else:
                m = RegularMember(full_name=full_name, email=email, role=role)
            m.password = password
            db.session.add(m)

    # Books data: (title, author, category, stock, isbn, publisher)
    books_data = [
        # Pemrograman
        ("Belajar Python dari Nol",             "Andi Prasetyo",              "Pemrograman",      4, "978-602-1234-01-1", "Gramedia"),
        ("Algoritma dan Struktur Data",          "Rinaldi Munir",              "Pemrograman",      3, "978-602-1234-02-2", "Informatika"),
        ("Pemrograman Web dengan Laravel",       "Eko Kurniawan",              "Pemrograman",      5, "978-602-1234-03-3", "Elexmedia"),
        ("Pemrograman Android untuk Pemula",     "Agus Hariyanto",             "Mobile Dev",       5, "978-602-1234-09-9", "Andi"),
        ("Dasar-Dasar Pemrograman Java",         "Bambang Hariyanto",          "Pemrograman",      4, "978-602-1234-31-1", "Informatika"),
        # Jaringan & Keamanan
        ("Jaringan Komputer Modern",             "Forouzan Alih Bahasa",       "Jaringan",         2, "978-602-1234-04-4", "Salemba"),
        ("Keamanan Sistem Informasi",            "Dony Ariyus",                "Keamanan",         3, "978-602-1234-05-5", "Andi"),
        # Basis Data
        ("Basis Data Relasional",                "Fathansyah",                 "Basis Data",       4, "978-602-1234-06-6", "Informatika"),
        ("SQL dan Manajemen Database",           "Kusrini",                    "Basis Data",       3, "978-602-1234-32-2", "Andi"),
        # AI & ML
        ("Kecerdasan Buatan",                    "Sri Kusumadewi",             "AI & ML",          3, "978-602-1234-07-7", "Graha Ilmu"),
        ("Machine Learning dengan Python",       "Roni Herdianto",             "AI & ML",          2, "978-602-1234-08-8", "Elex Media"),
        # Sistem Operasi
        ("Sistem Operasi Modern",                "Tanenbaum Alih Bahasa",      "Sistem Operasi",   3, "978-602-1234-10-0", "Erlangga"),
        # Matematika & Sains
        ("Matematika Diskrit",                   "Wahyudi Sutopo",             "Matematika",       4, "978-602-1234-11-1", "UNS Press"),
        ("Statistika untuk Penelitian",          "Sugiyono",                   "Statistika",       6, "978-602-1234-12-2", "Alfabeta"),
        ("Kalkulus Jilid 1",                     "Purcell Alih Bahasa",        "Matematika",       3, "978-602-1234-13-3", "Erlangga"),
        ("Fisika Dasar untuk Mahasiswa",         "Halliday Alih Bahasa",       "Sains",            3, "978-602-1234-14-4", "Erlangga"),
        ("Pengantar Teori Bilangan",             "Iwan Pranoto",               "Matematika",       2, "978-602-1234-15-5", "ITB Press"),
        # Manajemen & Bisnis
        ("Manajemen Proyek Teknologi Informasi", "Andi Offset Tim",            "Manajemen",        4, "978-602-1234-16-6", "Andi"),
        ("Kewirausahaan Digital",                "Hendro",                     "Bisnis",           5, "978-602-1234-17-7", "Erlangga"),
        ("Sistem Informasi Manajemen",           "Raymond McLeod Terjemahan",  "Manajemen",        3, "978-602-1234-18-8", "Salemba Empat"),
        ("Akuntansi Dasar",                      "Soemarso S.R.",              "Akuntansi",        4, "978-602-1234-19-9", "Salemba Empat"),
        ("Pemasaran Digital",                    "Ridwan Sanjaya",             "Bisnis",           3, "978-602-1234-20-0", "Elex Media"),
        # Sosial & Humaniora
        ("Metodologi Penelitian Kualitatif",     "Lexy J. Moleong",            "Penelitian",       5, "978-602-1234-21-1", "Remaja Rosdakarya"),
        ("Pengantar Ilmu Komunikasi",            "Deddy Mulyana",              "Komunikasi",       4, "978-602-1234-22-2", "Remaja Rosdakarya"),
        ("Sosiologi Pendidikan",                 "Nasution",                   "Sosiologi",        3, "978-602-1234-23-3", "Bumi Aksara"),
        ("Psikologi Umum",                       "Alex Sobur",                 "Psikologi",        4, "978-602-1234-24-4", "Pustaka Setia"),
        ("Hukum Teknologi Informasi",            "Ahmad Ramli",                "Hukum",            2, "978-602-1234-25-5", "Alumni"),
        # Pengembangan Diri & Umum
        ("Atomic Habits Edisi Indonesia",        "James Clear Terjemahan",     "Pengembangan Diri",5, "978-602-1234-26-6", "Gramedia"),
        ("The 7 Habits Terjemahan",              "Stephen Covey Terjemahan",   "Pengembangan Diri",4, "978-602-1234-27-7", "Binarupa"),
        ("Bahasa Indonesia untuk Mahasiswa",     "Widjono Hs.",                "Bahasa",           6, "978-602-1234-29-9", "Grasindo"),
    ]

    for title, author, category, stock, isbn, publisher in books_data:
        if not Book.query.filter_by(title=title).first():
            db.session.add(Book(
                title=title, author=author, category=category,
                stock=stock, isbn=isbn, publisher=publisher
            ))

    # Journals data: (title, author, category, stock, issue_number, publish_year)
    journals_data = [
        ("Jurnal Ilmu Komputer dan Informatika Vol.8",    "UBBG Press",                "Informatika",      1, "8",  2024),
        ("Jurnal Sistem Informasi Indonesia Vol.12",      "APSI",                      "Sistem Informasi", 2, "12", 2024),
        ("Jurnal Kecerdasan Buatan Vol.3",                "Tim Peneliti AI Nasional",  "AI & ML",          1, "3",  2025),
        ("Jurnal Jaringan dan Keamanan Siber Vol.6",      "IAII",                      "Keamanan",         1, "6",  2024),
        ("Jurnal Matematika dan Komputasi Vol.9",         "IndoMS",                    "Matematika",       2, "9",  2023),
        ("Jurnal Pendidikan Teknologi Informasi Vol.5",   "APTISI",                    "Pendidikan",       1, "5",  2025),
        ("Jurnal Manajemen dan Bisnis Digital Vol.4",     "FEB Universitas Indonesia", "Manajemen",        2, "4",  2024),
        ("Jurnal Kesehatan Masyarakat Indonesia Vol.11",  "Kemenkes RI",               "Kesehatan",        1, "11", 2023),
        ("Jurnal Hukum dan Teknologi Vol.2",              "FH Universitas Gadjah Mada","Hukum",            1, "2",  2025),
        ("Jurnal Lingkungan dan Sains Terapan Vol.7",     "LIPI",                      "Lingkungan",       1, "7",  2024),
    ]

    for title, author, category, stock, issue_number, publish_year in journals_data:
        if not Journal.query.filter_by(title=title).first():
            db.session.add(Journal(
                title=title, author=author, category=category,
                stock=stock, issue_number=issue_number, publish_year=publish_year
            ))

    # Thesis / Skripsi data: (title, author, category, stock, university, year)
    theses_data = [
        ("Implementasi Machine Learning untuk Deteksi Spam Email",      "Ahmad Fauzi",          "Skripsi", 1, "Universitas Bina Bangsa Getsempena", 2024),
        ("Sistem Informasi Perpustakaan Berbasis Web",                  "Siti Nurhaliza",       "Skripsi", 1, "Universitas Bina Bangsa Getsempena", 2024),
        ("Analisis Algoritma Sorting pada Dataset Besar",               "Muhammad Rizki",       "Skripsi", 1, "Universitas Syiah Kuala",            2023),
        ("Pengaruh Media Sosial terhadap Perilaku Belajar Mahasiswa",   "Dewi Rahmawati",       "Skripsi", 1, "Universitas Malikussaleh",           2024),
        ("Rancang Bangun Aplikasi Mobile Pemantau Kesehatan",           "Farhan Maulana",       "Skripsi", 1, "Universitas Bina Bangsa Getsempena", 2025),
        ("Optimasi Query Database Menggunakan Indexing",                "Nurul Huda",           "Skripsi", 1, "Universitas Syiah Kuala",            2023),
        ("Penerapan NLP untuk Analisis Sentimen Berita Lokal Aceh",     "Zulfikri Hamdani",     "Skripsi", 1, "Universitas Bina Bangsa Getsempena", 2025),
        ("Keamanan Jaringan Wireless pada Lingkungan Kampus",           "Mardhiyah",            "Skripsi", 1, "Universitas Malikussaleh",           2024),
        ("Perancangan Sistem ERP Skala UMKM Berbasis Cloud",            "Bagas Prayoga",        "Tesis",   1, "Universitas Gadjah Mada",            2024),
        ("Analisis Kinerja Protokol IoT pada Jaringan Sensor Nirkabel", "Irfan Maulana Yusuf",  "Tesis",   1, "Institut Teknologi Bandung",          2025),
    ]

    for title, author, category, stock, university, year in theses_data:
        if not Thesis.query.filter_by(title=title).first():
            db.session.add(Thesis(
                title=title, author=author, category=category,
                stock=stock, university=university, year=year
            ))

    db.session.commit()

    total_members = Member.query.count()
    total_books   = Book.query.count()
    total_journals = Journal.query.count()
    total_theses  = Thesis.query.count()

    print("=" * 55)
    print("  Seed selesai! Data yang sudah ada tetap aman.")
    print("=" * 55)
    print(f"  Member  : {total_members} akun")
    print(f"  Buku    : {total_books} judul")
    print(f"  Jurnal  : {total_journals} judul")
    print(f"  Skripsi : {total_theses} judul")
    print("=" * 55)
    print("  Login admin   -> admin@gmail.com / adminkelompok2")
    print("  Login regular -> reza@gmail.com  / reza1234")
    print("  Login premium -> fajar@gmail.com / fajar1234")
    print("=" * 55)