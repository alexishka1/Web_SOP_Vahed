# PROJECT_CONTEXT.md — RUANG MITRA

> **Nama Sistem:** RUANG MITRA — Sponsorship & Donation Management System  
> **Instansi:** PT BUMI Resources Tbk — Divisi Corporate Strategy and President Director Office  
> **Versi Dokumen:** 1.0 (Tahap 1 — Fondasi Sistem)  
> **Zona Waktu Standar:** `Asia/Jakarta` (WIB / UTC+7)  
> **Mata Uang Standar:** Rupiah Indonesia (`IDR` / `Rp`)

---

## 1. Latar Belakang & Konteks Bisnis

**RUANG MITRA** dikembangkan untuk mendukung digitalisasi dan implementasi **Pedoman Standar Operasional Prosedur (SOP) Pengelolaan Proposal Sponsorship dan Donasi** di lingkungan **Divisi Corporate Strategy and President Director Office, PT BUMI Resources Tbk**, berdasarkan temuan dan analisis kebutuhan dari laporan magang.

### 1.1 Permasalahan Kondisi Saat Ini (*As-Is*)

1. Belum adanya SOP tertulis yang terstandarisasi secara terpadu.
2. Pencatatan proposal masih tersebar di beberapa file Excel yang terpisah.
3. Belum tersedianya basis data terpusat untuk seluruh proposal masuk.
4. Kesulitan melakukan pelacakan (*tracking*) posisi dan status terkini proposal.
5. Belum adanya standar dan bobot evaluasi kelayakan proposal yang konsisten.
6. Keterlambatan tindak lanjut atas proposal yang masuk.
7. Ketidakkonsistenan format surat balasan (persetujuan maupun penolakan).
8. Kesulitan dalam pemeriksaan kelengkapan dokumen persyaratan pembayaran.
9. Pengarsipan dokumen fisik maupun digital belum terstruktur.
10. Ketergantungan tinggi terhadap instruksi verbal dan ingatan staf/peserta magang.

### 1.2 Tujuan Strategis Sistem (*To-Be*)

1. Mendigitalisasi proses administrasi sponsorship dan donasi dari penerimaan hingga pengarsipan.
2. Menyediakan basis data proposal terpusat (*single source of truth*).
3. Menstandarisasi prosedur kerja sesuai alur SOP yang jelas.
4. Mempermudah monitoring status, SLA tindak lanjut, dan distribusi proposal.
5. Mendukung proses pengambilan keputusan pimpinan berbasis data evaluasi.
6. Mengurangi kesalahan administratif dalam verifikasi, surat-menyurat, dan dokumen pembayaran.
7. Mempercepat pencarian riwayat proposal beserta bukti pendukungnya.
8. Mendukung transparansi dan akuntabilitas melalui *audit trail* lengkap.
9. Menyediakan panduan kerja digital (*Digital SOP*) bagi staf tetap maupun peserta magang.

### 1.3 Batasan Kebijakan & Tata Kelola Prototype

- Sistem **tidak** menyimpan atau menggunakan data rahasia perusahaan.
- Sistem **tidak** mengarang kebijakan resmi perusahaan.
- Seluruh parameter kebijakan yang belum disahkan secara formal (seperti kriteria & bobot evaluasi, tenggat waktu SLA tindak lanjut, format penomoran registrasi/surat, dan daftar syarat dokumen per entitas) dijadikan **konfigurasi prototype** melalui modul **System Settings** (`system_settings`) agar dapat disesuaikan sewaktu-waktu oleh Administrator tanpa mengubah kode program.
- Dalam hal pembayaran, sistem **hanya mengelola administrasi, verifikasi kelengkapan dokumen, dan monitoring status pembayaran**. Proses transfer dana aktual dilakukan melalui mekanisme resmi keuangan perusahaan di luar aplikasi.

---

## 2. Analisis Kebutuhan Sistem

### 2.1 Jalur Penerimaan Proposal

Seluruh proposal yang masuk melalui dua jalur utama bermuara ke satu basis data terpusat:

1. **Jalur Penyerahan Langsung (Fisik)**
   - Proposal diterima dalam bentuk dokumen fisik.
   - Staf melakukan registrasi data proposal ke sistem.
   - Staf mengunggah hasil *scan* dokumen proposal (PDF/gambar).
   - Staf mencatat kode/lokasi penyimpanan dokumen fisik (lemari/rak/map).
   - Sistem membuat nomor registrasi unik secara otomatis.

2. **Jalur Email**
   - **Metode Manual:** Staf menerima email, memasukkan metadata & informasi proposal ke formulir sistem, dan mengunggah file lampiran secara manual.
   - **Metode Otomatis:** Sistem terhubung ke *mailbox* menggunakan integrasi IMAP melalui TLS (dengan abstraksi siap pakai untuk OAuth 2.0), membaca email dari folder proposal yang dikonfigurasi, mengambil pengirim, subjek, tanggal, dan lampiran, lalu membentuk **draft registrasi proposal**. Staf wajib melakukan verifikasi/konfirmasi draft sebelum proposal masuk ke alur pemrosesan resmi.

### 2.2 Alur Proses Bisnis Utama (*End-to-End Workflow*)

```text
[Jalur Fisik / Email Manual / Draft Email Otomatis]
                      │
                      ▼
        1. Penerimaan Proposal (RECEIVED / DRAFT)
                      │
                      ▼
        2. Registrasi Proposal (REGISTERED)
                      │
                      ▼
        3. Verifikasi Kelengkapan (COMPLETENESS_CHECK ◄──► REVISION_REQUIRED)
                      │
                      ▼
        4. Evaluasi Kelayakan (UNDER_EVALUATION)
                      │
                      ▼
        5. Pengajuan kepada Pimpinan (SUBMITTED_TO_LEADERSHIP)
                      │
                      ▼
        6. Keputusan Pimpinan
           ├──► DITOLAK (REJECTED)
           │       ├──► Pembuatan Surat Penolakan
           │       ├──► Konfirmasi Pengiriman Surat
           │       └──► Pengarsipan (ARCHIVED)
           │
           └──► DISETUJUI (APPROVED)
                   ├──► Pembuatan Surat Persetujuan
                   ├──► Konfirmasi kepada Penyelenggara
                   ├──► Pengumpulan Dokumen Pembayaran
                   ├──► Verifikasi Dokumen Pembayaran (Finance)
                   ├──► Proses Pembayaran (Eksternal) & Update Status
                   ├──► Konfirmasi Pembayaran (Bukti Bayar)
                   └──► Pengarsipan (ARCHIVED)
```

### 2.3 Entitas Pembayaran

Sistem mendukung pencatatan administrasi pembayaran melalui tiga entitas berikut:

1. **PT BUMI Resources Tbk (`BUMI`)**
2. **PT Kaltim Prima Coal (`KPC`)**
3. **PT Arutmin Indonesia (`ARUTMIN`)**

Setiap entitas dapat memiliki daftar persyaratan dokumen pembayaran yang berbeda dan dikonfigurasi secara dinamis melalui master data/pengaturan prototype.

### 2.4 Peran Pengguna (*Role-Based Access Control*)

| Kode Role | Nama Tampilan | Tanggung Jawab Utama |
|---|---|---|
| `administrator` | Administrator | Mengelola pengguna, hak akses, konfigurasi sistem (*prototype settings*), serta master data entitas & kriteria. |
| `staff_corporate_strategy` | Staff Corporate Strategy | Registrasi proposal (langsung/email), verifikasi kelengkapan dokumen, evaluasi kelayakan, pengajuan rekomendasi, pembuatan surat, konfirmasi pengiriman, dan pengarsipan. |
| `pimpinan` | Pimpinan | Meninjau daftar proposal dan hasil evaluasi kelayakan, memberikan keputusan persetujuan/penolakan, menetapkan nominal disetujui, serta mencatat arahan/catatan keputusan. |
| `finance` | Finance | Memeriksa dokumen penagihan/pembayaran per entitas, memverifikasi kelengkapan administrasi pembayaran, memperbarui status proses pembayaran, dan mengunggah bukti pembayaran. |

### 2.5 Daftar 15 Modul Utama

| No | Modul | Blueprint Name | URL Prefix | Fokus Fungsional |
|---|---|---|---|---|
| 1 | Authentication | `auth` | `/auth` | Login, logout, sesi aman, manajemen profil/sandi dasar. |
| 2 | Dashboard | `dashboard` | `/dashboard` | Ringkasan KPI proposal, grafik status/nominal (Chart.js), pengingat SLA/tugas tertunda. |
| 3 | Proposal Management | `proposals` | `/proposals` | Registrasi langsung & manual, daftar & pencarian terpusat, detail, tracking status, verifikasi kelengkapan. |
| 4 | Email Integration | `email_integration` | `/email-integration` | Konfigurasi IMAP TLS / abstraksi OAuth 2.0, sinkronisasi mailbox folder proposal, tinjauan & verifikasi draft email. |
| 5 | Proposal Evaluation | `evaluations` | `/evaluations` | Penilaian kelayakan berbasis kriteria prototype, skor, catatan analisis, rekomendasi pengajuan ke Pimpinan. |
| 6 | Approval Management | `approvals` | `/approvals` | Antrean keputusan Pimpinan, setujui/tolak, penetapan nominal disetujui, catatan keputusan. |
| 7 | Letter Management | `letters` | `/letters` | Generasi surat persetujuan/penolakan konsisten (Word `.docx` / PDF), penomoran surat, konfirmasi pengiriman. |
| 8 | Payment Management | `payments` | `/payments` | Pemilihan entitas (BUMI/KPC/Arutmin), ceklis dokumen pembayaran, verifikasi Finance, status pembayaran & bukti transfer. |
| 9 | Document Archive | `archives` | `/archives` | Penyimpanan terstruktur dokumen digital, referensi lokasi map/rak fisik, pencarian arsip cepat. |
| 10 | Reporting | `reports` | `/reports` | Rekapitulasi periodik, laporan realisasi per entitas & kategori, ekspor Excel (`.xlsx`) dan PDF. |
| 11 | Digital SOP | `sop` | `/sop` | Panduan interaktif SOP Sponsorship & Donasi, alur langkah kerja, referensi bagi staf & peserta magang. |
| 12 | Notification | `notifications` | `/notifications` | Notifikasi internal perubahan status, pengingat tindak lanjut/SLA, status terbaca. |
| 13 | User Management | `users` | `/users` | CRUD akun pengguna, aktivasi/deaktivasi, penetapan role, reset kata sandi. |
| 14 | Activity Logs | `activity_logs` | `/activity-logs` | Jejak audit (*audit trail*) aktivitas pengguna, perubahan status, aksi sensitif, timestamp WIB. |
| 15 | System Settings | `settings` | `/settings` | Pengaturan parameter prototype (SLA, bobot evaluasi, format nomor, entitas & syarat dokumen, IMAP config non-rahasia). |

---

## 3. Arsitektur Perangkat Lunak

### 3.1 Gaya Arsitektur

Aplikasi dibangun menggunakan pola **Modular Monolith dengan Layered Architecture** di atas **Flask Application Factory** dan **Flask Blueprints**.

```text
+-----------------------------------------------------------------------+
|                         Presentation Layer                            |
|   Blueprints (Routes & WTForms) + Jinja2 (Tailwind, Alpine, Chart.js) |
+-----------------------------------+-----------------------------------+
                                    | Memanggil Service / Validasi
                                    ▼
+-----------------------------------------------------------------------+
|                       Service / Business Layer                        |
|  Business Rules, State Transitions, Audit Logger, Numbering, Notif    |
+--------------------+----------------------------------+---------------+
                     |                                  |
                     ▼                                  ▼
+------------------------------------+  +-------------------------------+
|        Domain & Data Layer         |  |   Integrations & Adapters     |
|  SQLAlchemy Models & Repositories  |  | Email (IMAP TLS / OAuth2 API) |
|     SQLite (Dev) / PostgreSQL      |  | Docs (OpenPyXL/ReportLab/Docx)|
+------------------------------------+  +-------------------------------+
```

### 3.2 Prinsip Separation of Concerns

1. **Routes (`app/blueprints/<module>/routes.py`)**: Hanya menangani HTTP request/response, parsing form/query, dekorator otorisasi (`@login_required`, `@role_required`), dan pemanggilan service. Tidak menulis query SQL kompleks atau logika bisnis di route.
2. **Forms (`app/blueprints/<module>/forms.py` / `app/forms/`)**: Validasi input server-side menggunakan Flask-WTF & WTForms plus CSRF protection otomatis.
3. **Services (`app/services/`)**: Menampung logika bisnis murni, validasi transisi status SOP, orkestrasi transaksi database, dan pencatatan `ActivityLog`.
4. **Models (`app/models/`)**: Skema relasional SQLAlchemy 2.x dengan konvensi penamaan constraint eksplisit (`MetaData(naming_convention=...)`) untuk menjamin kelancaran migrasi Alembic baik di SQLite maupun PostgreSQL.
5. **Integrations (`app/integrations/`)**:
   - `email/`: Abstraksi `EmailProviderInterface` dengan implementasi `ImapTlsClient` dan kerangka `OAuth2ProviderAdapter` agar mekanisme autentikasi email dapat diperluas tanpa menyentuh modul proposal.
   - `documents/`: Abstraksi generator dokumen untuk laporan Excel (`OpenPyXL`), PDF (`ReportLab`), dan surat Word (`python-docx`).
6. **Utils (`app/utils/`)**: Pembantu lintas modul (*cross-cutting*), mencakup format mata uang Rupiah (`format_idr`), pengelolaan waktu `Asia/Jakarta` (`now_jakarta`, `to_jakarta`, `format_datetime_id`), dekorator RBAC (`role_required`), pencatat audit, dan validasi file unggahan.

### 3.3 Keamanan & Kompatibilitas Database

- **Password Hashing:** `werkzeug.security.generate_password_hash` & `check_password_hash`.
- **CSRF Protection:** `Flask-WTF` `CSRFProtect` aktif secara global pada seluruh form dan endpoint mutasi.
- **Role-Based Access Control (RBAC):** Dekorator `@role_required(...)` memverifikasi status autentikasi dan role pengguna di sisi backend (mengembalikan HTTP `403 Forbidden` jika tidak berwenang).
- **Audit Trail:** Setiap aksi kritikal tercatat ke tabel `activity_logs` dengan informasi aktor, modul, aksi, target entitas, ringkasan detail, IP address, dan waktu `Asia/Jakarta`.
- **Kompatibilitas SQLite & PostgreSQL:**
  - Development lokal menggunakan SQLite (`instance/ruang_mitra_dev.db`).
  - Produksi/pengembangan lanjut mendukung PostgreSQL via `DATABASE_URL` (`postgresql+psycopg://...`).
  - Seluruh migrasi dikelola terpusat oleh `Flask-Migrate` (Alembic) dengan `naming_convention` standar dan tipe data portabel (menghindari SQL spesifik vendor).

---

## 4. Peta Model Data (27 Tabel Terimplementasi — Tahap Database Architecture)

Seluruh skema relasional 27 tabel telah diimplementasikan dan terdokumentasi rinci beserta Mermaid ERD serta status workflow di `DATABASE_DOCUMENTATION.md`:

- **RBAC & Audit (6 Tabel):** `users`, `roles`, `permissions`, `role_permissions`, `activity_logs`, `system_settings`.
- **Master Data & Email Integration (5 Tabel):** `organizations`, `proposal_channels`, `proposal_categories`, `email_messages`, `email_attachments`.
- **Proposal, Evaluasi, & Keputusan (7 Tabel):** `proposals` (dengan penomoran otomatis `SP-YYYY-NNNN` / `DN-YYYY-NNNN` dan 14 status resmi), `proposal_documents`, `proposal_status_histories`, `evaluation_criteria`, `proposal_evaluations`, `evaluation_scores`, `proposal_approvals`.
- **Surat & Administrasi Pembayaran (6 Tabel):** `letter_templates`, `letters`, `payment_entities` (`BUMI`, `KPC`, `ARUTMIN`), `payment_requirements`, `payments`, `payment_documents`.
- **Notifikasi & SOP Digital (3 Tabel):** `notifications`, `sop_categories`, `sop_documents`.

---

## 5. Standar Kode & Lokalisasi

- **Bahasa Antarmuka (UI):** Bahasa Indonesia baku dan profesional (label menu, judul halaman, tombol, pesan validasi, status).
- **Bahasa Kode:** Bahasa Inggris untuk seluruh nama paket, modul, kelas, fungsi, variabel, tabel, dan kolom database.
- **Format Angka & Mata Uang:** `Rp 15.000.000` (pemisah ribuan titik, tanpa desimal default kecuali diperlukan).
- **Zona Waktu:** Seluruh tampilan tanggal dan waktu dikonversi ke `Asia/Jakarta` (WIB).
