# DEVELOPMENT_PROGRESS.md — RUANG MITRA

Catatan progres pengembangan aplikasi **RUANG MITRA (Sponsorship & Donation Management System — PT BUMI Resources Tbk, Divisi Corporate Strategy and President Director Office)** secara bertahap dan terstruktur.

---

## Ringkasan Tahapan Pengembangan

| Tahap | Fokus Utama | Status | Tanggal Update |
|---|---|---|---|
| **Tahap 1** | Analisis Kebutuhan, Arsitektur, & Fondasi Proyek Flask | Selesai | 2026-12-14 |
| **Tahap 2** | Database Architecture (27 Tabel, Workflow, Numbering, Seeder, ERD) | Selesai | 2026-12-14 |
| **Tahap 3** | Design System, Application Layout, & Reusable UI Components | Selesai | 2026-12-14 |
| **Tahap 4** | Authentication, User Management, RBAC Aktif, System Settings & Activity Logs | Direncanakan | - |
| **Tahap 5** | Core Workflow Proposal: Registrasi Langsung & Email Manual, Evaluasi, & Approval | Direncanakan | - |
| **Tahap 6** | Letter Management (Word/PDF), Payment Management (BUMI/KPC/Arutmin), & Document Archive | Direncanakan | - |
| **Tahap 7** | Email Integration Otomatis (IMAP TLS / OAuth2), Reporting (Excel/PDF), Digital SOP, & Notification | Direncanakan | - |
| **Tahap 8** | Penguatan Keamanan, UAT Data Dummy Lengkap, & Persiapan Migrasi PostgreSQL | Direncanakan | - |

---

## Log Detail Tahap 1 — Fondasi Proyek

### Target Pekerjaan Tahap 1
- [x] Analisis kebutuhan sistem berdasarkan latar belakang, proses bisnis, entitas pembayaran, dan role.
- [x] Perancangan software architecture (Application Factory, Blueprints, Services, Models, Integrations, Utils).
- [x] Pembuatan struktur folder project modular.
- [x] Konfigurasi environment (`app/config.py`, `.env.example`, `.gitignore`, `python-dotenv`).
- [x] Konfigurasi database SQLAlchemy 2.x + Flask-Migrate (SQLite lokal + kompatibilitas PostgreSQL).
- [x] Inisialisasi model fondasi (`Role`, `User`, `SystemSetting`, `ActivityLog`) dan migrasi awal Alembic.
- [x] Penyediaan utilitas fondasi: format Rupiah (`IDR`), zona waktu `Asia/Jakarta`, RBAC decorator (`@role_required`), dan audit logger.
- [x] Penyediaan kerangka abstraksi integrasi Email (IMAP TLS + OAuth 2.0) dan Dokumen (OpenPyXL, ReportLab, python-docx).
- [x] Registrasi Blueprint untuk `core` dan seluruh 15 modul utama.
- [x] Pembuatan UI shell responsif berbahasa Indonesia (Tailwind CSS, Alpine.js, Lucide Icons, Chart.js) + halaman error `403`, `404`, `500`.
- [x] Penyusunan dokumentasi (`README.md`, `PROJECT_CONTEXT.md`, `DEVELOPMENT_PROGRESS.md`).
- [x] Verifikasi eksekusi lokal (`python run.py`, `/health`, `/dashboard/`, `/favicon.ico`), integrasi database (`flask db check`, `PRAGMA foreign_keys=ON`), dan pengujian otomatis (`pytest -v` — 32 pengujian lulus).

### Catatan Pemeriksaan & Perbaikan Bug (Pasca-Tahap 1)
- **Integritas Foreign Key SQLite:** Menambahkan event listener SQLAlchemy `connect` di `app/extensions.py` untuk mengaktifkan `PRAGMA foreign_keys=ON` agar constraint `ondelete="RESTRICT"` dan `SET NULL` berjalan konsisten dengan PostgreSQL.
- **Penghapusan Error 404 `/favicon.ico`:** Menambahkan ikon SVG (`app/static/img/favicon.svg`), tag `<link rel="icon">` di `base.html`, dan route `/favicon.ico` pada Blueprint `core`.
- **Validasi Frontend & Handler 405:** Menambahkan validasi sisi klien berbahasa Indonesia (Alpine.js) pada form login (`auth/login.html`), menyembunyikan tombol "Masuk" di topbar saat berada di halaman autentikasi, menambahkan `overflow-x-hidden` untuk ketahanan layout responsif mobile, serta menambahkan handler halaman error `405` berbahasa Indonesia.
- **Kendala Browser Console:** Inspeksi Chrome DevTools otomatis tidak dapat dijalankan karena Google Chrome di mesin lokal belum mengaktifkan *remote debugging* (`DevToolsActivePort` tidak ditemukan); verifikasi UI, link/tombol HTML, skrip CDN, dan respons HTTP dilakukan langsung melalui server lokal dan pengujian otomatis.

### Catatan Teknis Tahap 1
- Rute modul bisnis pada Tahap 1 masih berupa *blueprint skeleton* yang menampilkan status kesiapan modul agar struktur navigasi dan arsitektur dapat langsung diverifikasi secara lokal.
- Penguncian rute penuh menggunakan `@login_required` dan `@role_required` pada modul bisnis akan diaktifkan pada Tahap 2 bersamaan dengan aktivasi modul Authentication dan User Management serta seeding role/user awal.
- Infrastruktur keamanan (password hashing, CSRFProtect, RBAC decorator, audit log service) sudah aktif dan diuji pada Tahap 1.

---

## Log Detail Tahap 2 — Database Architecture

### Target Pekerjaan Tahap 2
- [x] Implementasi 27 tabel relasional ternormalisasi menggunakan SQLAlchemy 2.x (`app/models/`).
- [x] Perluasan tabel `proposals` dengan seluruh kolom inti, tipe `Sponsorship`/`Donasi`, jalur `Langsung`/`Email`, metode `Manual`/`Otomatis`, presisi `Numeric(18, 2)`, serta `deleted_at` (soft delete).
- [x] Implementasi 14 status resmi proposal (`DRAFT` hingga `ARCHIVED`), pemetaan label Bahasa Indonesia, aturan transisi valid, dan `proposal_status_histories` (`app/services/proposal_workflow_service.py`).
- [x] Implementasi penomoran registrasi otomatis aman konkurensi (`SP-YYYY-NNNN` dan `DN-YYYY-NNNN`) beserta proteksi imutabilitas setelah didaftarkan (`app/services/numbering_service.py`).
- [x] Implementasi master entitas pembayaran (`PT BUMI Resources Tbk`, `PT Kaltim Prima Coal`, `PT Arutmin Indonesia`) beserta konfigurasi `payment_requirements` spesifik per entitas.
- [x] Implementasi pencegahan duplikasi email berbasis `(mailbox_account, rfc_message_id)` dan relasi `source_email_id` unik.
- [x] Pembuatan migrasi Alembic (`5d3925c45df2_add_complete_27_table_database_.py`) dan penerapannya ke SQLite lokal (`flask db upgrade`).
- [x] Pembuatan seeder data demo Bahasa Indonesia (`app/seeders.py` & `flask --app run.py seed`): 5 user, 20 organisasi fiktif, 50 proposal dummy lengkap lintas status dan entitas pembayaran.
- [x] Penyusunan `DATABASE_DOCUMENTATION.md` lengkap dengan Mermaid ERD, kamus tabel, dokumentasi relasi, dan status workflow.
- [x] Penambahan pengujian integritas database, konkurensi penomoran, workflow, anti-duplikasi email, dan seeder (`pytest -v` — 38 pengujian lulus).

---

## Log Detail Tahap 3 — Design System, Layout & Reusable UI Components

### Target Pekerjaan Tahap 3
- [x] Penetapan design tokens (`#10283D`, `#173B54`, `#00776A`, `#006458`, `#F4F7FA`, `#FFFFFF`, `#172B3A`, `#64748B`, `#E2E8F0`, `#16A34A`, `#D97706`, `#DC2626`, `#2563EB`) di `app/static/css/app.css` & konfigurasi Tailwind di `base.html`.
- [x] Penerapan hirarki tipografi Plus Jakarta Sans / Inter dengan fallback sistem dan skala 12px–30px.
- [x] Pembuatan vertical sidebar (`_sidebar.html`) lengkap dengan logo geometris Ruang Mitra, kelompok menu terstruktur, filter role, collapsible desktop state (`localStorage`), expandable submenu, dan mobile drawer.
- [x] Pembuatan top navigation (`_topbar.html`) dengan breadcrumb, global search (`/`), notification bell + counter, dan profile dropdown.
- [x] Implementasi 31 komponen UI reusable (Jinja2 macros) di `app/templates/components/` (`buttons.html`, `forms.html`, `data_display.html`, `feedback.html`, `navigation.html`).
- [x] Standarisasi warna dan label teks untuk seluruh 14 status badge (`PROPOSAL_STATUS_STYLES`).
- [x] Pembuatan halaman UI Component Showcase (`/design-system/`) dan pembaruan contoh Dashboard enterprise (`/dashboard/`), login, modul shell, serta halaman error.
- [x] Penyusunan dokumentasi `DESIGN_SYSTEM.md`.
- [x] Verifikasi eksekusi lokal, responsivitas markup, filter role sidebar, dan pengujian otomatis (`pytest -v` — 42 pengujian lulus).

---

## Rencana Pekerjaan Berikutnya (Tahap 4)

1. Implementasi penuh **Authentication** (`login`, `logout`, pembaruan kata sandi, proteksi sesi, pencatatan `last_login_at`).
2. Implementasi penuh **User Management** (CRUD pengguna, aktivasi/nonaktif akun, pengelolaan role & izin RBAC oleh Administrator).
3. Implementasi penuh **System Settings** (kelola kriteria evaluasi prototype, tenggat SLA, format nomor registrasi, persyaratan dokumen per entitas pembayaran, dan konfigurasi non-rahasia).
4. Implementasi penuh **Activity Logs** (tampilan filter & pencarian jejak audit).
5. Pengaktifan guard `@login_required` dan `@role_required(...)` pada seluruh modul aplikasi.
