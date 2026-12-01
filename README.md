# Portofolio Pribadi: Django + MySQL

Proyek akhir *Website Portofólio Pessoál ho Django no Database*.
Teknologi: Python, Django 5.2, HTML5, CSS3, JavaScript, Bootstrap 5, MySQL/MariaDB, Django Admin.

## 1. Cara menjalankan (Windows / XAMPP)

1. **Nyalakan MySQL** (XAMPP → Start pada *MySQL*, atau service MariaDB).
2. **Buat database `db_portfolio`** (pilih salah satu):
   - Command line: `mysql -u root -p < db_setup.sql`
   - atau di MariaDB: `CREATE DATABASE db_portfolio CHARACTER SET utf8mb4;`
3. Buka terminal **di folder yang berisi `manage.py`** (cek dengan `dir`; kalau tidak ada, masuk satu folder lagi dengan `cd portfolio_deonisio`), lalu:

```bash
# (opsional) virtual environment, boleh dilewati:
#   python -m venv venv  ->  venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate         # membuat 8 tabel di db_portfolio
python manage.py seed_portfolio  # mengisi data awal + akun admin
python manage.py runserver
```

4. Buka **http://127.0.0.1:8000/** (website) dan **http://127.0.0.1:8000/admin/** (dashboard admin).

**Akun admin awal:** username `admin`, password `admin12345`. Segera ganti setelah login
(klik *Change password* di kanan atas dashboard).

Kalau MySQL kamu memakai password: `set DB_PASSWORD=passwordkamu` (Windows) sebelum `migrate`.
Pengaturan lain (nama DB, user, host, port) ada di `.env.example`.

## 2. Fitur sesuai tugas

Navbar punya **7 menu** sesuai soal: Home, About, Education, Skills, Projects, Experience, Contact.

| Bagian | Isi |
|---|---|
| **Home** | Nama lengkap, foto profil (kartu ID), profesi (efek mengetik), intro singkat, tombol *Contact Me* |
| **About Me** | Biografia, deskripsi tentang diri, tanggal lahir (opsional), tempat tinggal, email, telepon |
| **Education** | Institusi, jenjang, tahun mulai dan selesai |
| **Skills** | Python, Django, Java, HTML, CSS, JavaScript, MySQL, PHP, dll. |
| **Projects** | Nama, deskripsi, foto, teknologi, link, plus halaman detail tiap proyek |
| **Experience** (opsional) | Institusi, jabatan, tanggal mulai dan selesai, deskripsi |
| **Contact** | Nama, email, subjek, pesan, tombol *Send Message* (tersimpan di database) |
| **Certificates** (tambahan) | Galeri sertifikat dengan tampilan besar (modal) |
| **Comments** (tambahan) | Pengunjung bisa menulis komentar (nama, komentar, foto opsional); tampil dengan waktu "2 days ago" |
| **Soft skills** | Dari CV: komunikasi, teamwork, bertanggung jawab, disiplin, cepat belajar |

**Dashboard admin** (`/admin/`): login/logout, kelola profil, education, skills, projects, experience,
certificates, **baca pesan dari pengunjung** (pesan baru ditandai ● New), dan **sembunyikan/hapus komentar**.

**Model / tabel database:** `Profile`, `Education`, `Skill`, `Project`, `Experience`, `ContactMessage`
(+ `Certificate` dan `Comment` sebagai tambahan).

## 2b. Kalau kamu sudah pernah menjalankan versi sebelumnya (upgrade)

Cukup dua perintah, database tidak perlu dihapus:

```bash
python manage.py migrate                 # menambah tabel Comment, kolom deskripsi diri, kategori skill baru
python manage.py seed_portfolio --reset  # memuat ulang isi dari CV (perubahan manual di admin akan tertimpa)
```

## 3. Mengubah isi website

Semua isi bisa diubah dari **/admin/** tanpa menyentuh kode:

- **Profile**: email, telepon, link GitHub/LinkedIn/Instagram/TikTok, tanggal lahir, foto, upload CV (tombol *Download CV* muncul otomatis).
- **Education**: unggah **logo tiap sekolah** di kolom *Logo*. Kalau kosong, otomatis tampil monogram (mis. EBC, SDS).
- **Experience**: satu baris deskripsi = satu poin.
- **Skills**: tambah skill baru. Kolom *icon* diisi nama devicon (`python`, `php`, `git`, `linux`) atau ikon Bootstrap (`bi-keyboard`, `bi-people`). Kategori *Soft skill* tampil di bagian About.
- **Projects**: unggah foto/screenshot proyek, isi link, dan urutan tampil. Cover *Kelas Kami* sekarang memakai fotomu: ganti dengan foto kelas di sini.

Mulai ulang isi awal dari nol: `python manage.py seed_portfolio --reset`.

## 4. Struktur folder

```
config/        pengaturan Django (settings.py, urls.py)
portfolio/     models.py, views.py, admin.py, forms.py, management/commands/seed_portfolio.py
templates/     base.html, portfolio/index.html, portfolio/project_detail.html
static/        css/style.css, js/main.js, vendor/ (Bootstrap 5 lokal), img/skills/ (ikon lokal)
media/         foto dan sertifikat yang diunggah
seed_assets/   gambar untuk data awal
```

## 5. Kalau ada error

| Pesan | Solusi |
|---|---|
| `Can't connect to MySQL server ... WinError 10061` | MySQL belum menyala. Buka XAMPP Control Panel → klik **Start** pada MySQL, lalu ulangi. |
| `Unknown database 'db_portfolio'` | Langkah 2 belum dijalankan. |
| `Table '...' already exists` atau `doesn't exist` setelah `migrate` yang gagal di tengah | Hapus lalu buat ulang database (phpMyAdmin → `db_portfolio` → Drop, lalu buat lagi dengan collation `utf8mb4_unicode_ci`), kemudian jalankan `migrate` dan `seed_portfolio` lagi. |
| `can't open file '...manage.py'` | Terminal belum berada di folder yang berisi `manage.py` (lihat langkah 3). |
| `Access denied for user 'root'` | Isi password: `set DB_PASSWORD=...` |
| `MariaDB 10.6 or later is required (found 10.4.x)` | Sudah ditangani di `config/__init__.py` (XAMPP dengan MariaDB 10.4 bisa langsung dipakai). Pastikan memakai versi ZIP terbaru. |
| `cryptography package is required` | `pip install cryptography` (sudah ada di requirements.txt). |
