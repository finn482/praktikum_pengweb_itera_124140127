# Praktikum Pemrograman Web — Pertemuan 7

## Identitas Praktikan

- **Nama:** Alfino Putra Ruslim
- **NIM:** 124140127
- **Program Studi:** Teknik Informatika
- **Kampus:** Institut Teknologi Sumatera (ITERA)
- **Kelas Praktikum:** RA

## Deskripsi Aplikasi

Project ini adalah REST API sederhana untuk mengelola kategori dan produk. Contohnya, kategori **Elektronik** berisi produk Keyboard Mekanik. API bisa dipakai untuk menambah, melihat, mengubah, dan menghapus data. Saya memakai domain produk supaya berbeda dari tugas Matakuliah di pertemuan sebelumnya.

## Model dan Relasi

Ada dua model SQLAlchemy:

- `Category` disimpan pada tabel `categories`. Satu kategori dapat memiliki banyak produk melalui relationship `products`.
- `Product` disimpan pada tabel `products`. Kolom `category_id` menjadi foreign key ke `categories.id`, dan relationship `category` digunakan untuk mengakses kategori produk.

Relasi ini berarti produk harus memiliki kategori yang valid. Kategori yang masih memiliki produk tidak dapat dihapus. SKU produk dan nama kategori juga dibuat unik.

## Teknologi

Python, Pyramid, SQLAlchemy ORM, PostgreSQL, Alembic, Marshmallow, `python-dotenv`, dan pytest dengan WebTest.

## Struktur Utama

```text
alfino_putra_ruslim_124140127_pertemuan7/
├── .env.example
├── .gitignore
├── development.ini
├── production.ini
├── pytest.ini
├── setup.py
└── products_api/
    ├── alembic/
    │   ├── env.py
    │   └── versions/
    ├── models/
    │   ├── entities.py
    │   └── meta.py
    ├── schemas/entities.py
    ├── scripts/initialize_db.py
    ├── services/entities.py
    ├── tests/test_api.py
    ├── views/api.py
    ├── __init__.py
    └── routes.py
```

## Persyaratan

- Python 3.10–3.13 sesuai materi praktikum.
- PostgreSQL 15 atau lebih baru, berjalan lokal atau lewat Docker.
- Git.

Perintah di bawah ditulis untuk PowerShell dari folder tugas ini.

## Instalasi dan Konfigurasi

1. Buka folder tugas di VS Code, lalu buka terminal PowerShell.
2. Buat dan aktifkan virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   Kalau PowerShell menolak aktivasi script, jalankan `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, lalu aktifkan lagi.

3. Pasang dependency aplikasi dan testing:

   ```powershell
   python -m pip install --upgrade pip
   pip install -e ".[testing]"
   ```

4. Pastikan PostgreSQL aktif, kemudian buat database kosong bernama `products_api_db`. Contoh lewat `psql`:

   ```powershell
   psql -U postgres -h localhost -c "CREATE DATABASE products_api_db;"
   ```

   Jika database tersebut sudah ada, langkah ini tidak perlu diulang.

5. Salin `.env.example` menjadi `.env` di root folder tugas, lalu isi kredensial PostgreSQL lokal yang benar. Contoh format:

   ```dotenv
   DB_USER=postgres
   DB_PASSWORD=password_postgres_anda
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=products_api_db
   ```

   `.env` tidak diunggah ke GitHub. Jangan menaruh password database di file yang akan dipush.

## Migrasi dan Data Awal

Jalankan dari root folder tugas setelah PostgreSQL aktif dan `.env` sudah benar:

```powershell
alembic -c development.ini revision --autogenerate -m "migration berikutnya"
alembic -c development.ini upgrade head
python -m products_api.scripts.initialize_db
```

Revisi awal yang sudah dibuat oleh Alembic ada di `products_api/alembic/versions/20261208_d0115b8f0656_create_categories_and_products_tables.py`. Perintah `revision --autogenerate` di atas hanya diperlukan bila model berubah di kemudian hari; untuk database baru cukup jalankan `alembic -c development.ini upgrade head`, lalu seeding.

Script seeding aman dijalankan berulang kali: kategori diperiksa lewat nama dan produk lewat SKU sebelum ditambahkan.

## Menjalankan Server

```powershell
pserve development.ini
```

Server development berjalan di `http://localhost:6543`. Biarkan terminal server tetap terbuka saat menguji API. File `development.ini` menggunakan `DATABASE_URL` bila environment variable itu disetel; jika tidak, aplikasi membangun URL dari `.env`.

## Endpoint API

Semua endpoint resource menggunakan prefix `/api/v1` dan menerima atau mengembalikan JSON.

| Method | Endpoint | Kegunaan | Sukses |
|---|---|---|---|
| GET | `/api/v1/categories` | Daftar kategori | 200 |
| POST | `/api/v1/categories` | Tambah kategori | 201 |
| GET | `/api/v1/categories/{id}` | Detail kategori | 200 |
| PUT | `/api/v1/categories/{id}` | Ubah sebagian data kategori | 200 |
| DELETE | `/api/v1/categories/{id}` | Hapus kategori tanpa produk terkait | 200 |
| GET | `/api/v1/products` | Daftar produk | 200 |
| POST | `/api/v1/products` | Tambah produk | 201 |
| GET | `/api/v1/products/{id}` | Detail produk | 200 |
| PUT | `/api/v1/products/{id}` | Ubah sebagian data produk | 200 |
| DELETE | `/api/v1/products/{id}` | Hapus produk | 200 |

ID yang tidak ditemukan mengembalikan `404`. Input JSON atau nilai yang tidak lolos validasi mengembalikan `400`. Kategori yang masih memiliki produk juga ditolak saat akan dihapus.

Contoh membuat kategori:

```json
{
  "name": "Elektronik",
  "description": "Perangkat elektronik dan aksesorinya"
}
```

Contoh membuat produk (gunakan `category_id` dari respons kategori):

```json
{
  "name": "Keyboard Mekanik",
  "description": "Keyboard untuk penggunaan harian",
  "price": 450000,
  "sku": "ELK-001",
  "category_id": 1
}
```

Respons produk menyertakan kategori terkait:

```json
{
  "id": 1,
  "name": "Keyboard Mekanik",
  "description": "Keyboard untuk penggunaan harian",
  "price": 450000.0,
  "sku": "ELK-001",
  "is_active": true,
  "category_id": 1,
  "category": {
    "id": 1,
    "name": "Elektronik",
    "description": "Perangkat elektronik dan aksesorinya",
    "created_at": "2026-12-08T..."
  },
  "created_at": "2026-12-08T...",
  "updated_at": "2026-12-08T..."
}
```

Nama kategori minimal 2 karakter, SKU wajib unik, harga harus lebih dari nol, dan kategori harus tersedia. `PUT` menerima field yang mau diubah saja; SKU tidak bisa diubah setelah produk dibuat.

## Pengujian Otomatis

Jalankan dari root folder tugas:

```powershell
python -m pytest -q
```

Test memakai database SQLite sementara per test agar tidak mengubah data PostgreSQL development. Ada enam test untuk pembuatan/list kategori, validasi, CRUD produk, relasi kategori, ID yang tidak ditemukan, dan larangan menghapus kategori yang masih dipakai. Hasil pemeriksaan lokal saat pengerjaan: **6 passed**.

## Frontend Bonus

Frontend React bonus tidak dibuat pada project ini; tugas ini berfokus pada backend REST API. Untuk pengujian manual, Postman atau Insomnia bisa dipakai, atau gunakan `Invoke-RestMethod` di PowerShell.

## Screenshot Bukti

Screenshot hasil pengujian disimpan di folder `Screenshots/`. Nama file dibuat berdasarkan urutan waktu pengambilan supaya mudah dicocokkan dengan output terminal yang saya jalankan. Saya tidak menambahkan screenshot buatan; semua gambar di bawah berasal dari proses pengujian project.

### Bukti terminal 1

![Bukti terminal 1](Screenshots/01-bukti-terminal-212704.png)

### Bukti terminal 2

![Bukti terminal 2](Screenshots/02-bukti-terminal-214049.png)

### Bukti terminal 3

![Bukti terminal 3](Screenshots/03-bukti-terminal-214230.png)

### Bukti terminal 4

![Bukti terminal 4](Screenshots/04-bukti-terminal-214244.png)

Screenshot tambahan yang masih disarankan untuk laporan lengkap adalah hasil `pytest -q`, output migrasi/seeding, POST produk dengan status 201, dan validasi input dengan status 400 jika belum terlihat pada empat gambar di atas.

## File yang Tidak Diunggah

`.gitignore` mengecualikan virtual environment, file `.env`, cache Python, database lokal, cache pytest, dan `node_modules`. File `.env.example` hanya berisi format variabel, bukan kredensial pribadi.
