# RUANG MITRA — Sponsorship & Donation Management System

Aplikasi web internal **PT BUMI Resources Tbk** (**Divisi Corporate Strategy and President Director Office**) untuk mendukung digitalisasi dan standarisasi Pedoman Standar Operasional Prosedur (SOP) pengelolaan proposal sponsorship dan donasi.

> **Status Proyek:** Tahap 1 — Fondasi Proyek (Arsitektur Modular, Konfigurasi Database & Migrasi, Keamanan Dasar, Blueprint 15 Modul, dan UI Shell).

---

## Ringkasan Fitur & Lingkup Sistem

- **Jalur Penerimaan Terintegrasi:** Penyerahan langsung (fisik + scan + lokasi simpan) dan Email (input manual maupun sinkronisasi folder proposal otomatis via IMAP TLS / abstraksi OAuth 2.0 menjadi *draft*).
- **Alur SOP End-to-End:** Penerimaan → Registrasi Otomatis → Verifikasi Kelengkapan → Evaluasi Kelayakan → Keputusan Pimpinan → Surat Persetujuan/Penolakan → Monitoring Administrasi Pembayaran → Pengarsipan.
- **Entitas Pembayaran:** Mendukung pencatatan administrasi pembayaran melalui **PT BUMI Resources Tbk (BUMI)**, **PT Kaltim Prima Coal (KPC)**, dan **PT Arutmin Indonesia** (transfer dana tetap melalui mekanisme resmi perusahaan di luar aplikasi).
- **Empat Role Pengguna:** `Administrator`, `Staff Corporate Strategy`, `Pimpinan`, dan `Finance`.
- **15 Modul Terdaftar:** Authentication, Dashboard, Proposal Management, Email Integration, Proposal Evaluation, Approval Management, Letter Management, Payment Management, Document Archive, Reporting, Digital SOP, Notification, User Management, Activity Logs, dan System Settings.

---

## Arsitektur & Struktur Folder

Aplikasi menggunakan pola **Modular Monolith (Layered Architecture)** di atas **Flask Application Factory** dan **Blueprints**:

```text
c:\web SOP_Vahed/
├── app/
│   ├── __init__.py              # Flask Application Factory (create_app)
│   ├── config.py                # Konfigurasi environment (Development, Testing, Production)
│   ├── constants.py             # Registry 15 modul, 4 role, 3 entitas pembayaran, status SOP
│   ├── extensions.py            # SQLAlchemy (naming convention), Migrate, LoginManager, CSRFProtect
│   ├── blueprints/              # Presentation Layer: 1 core + 15 domain Blueprints
│   │   ├── __init__.py
│   │   ├── common.py
│   │   ├── core/                # / dan /health
│   │   ├── auth/                # /auth
│   │   ├── dashboard/           # /dashboard
│   │   ├── proposals/           # /proposals
│   │   ├── email_integration/   # /email-integration
│   │   ├── evaluations/         # /evaluations
│   │   ├── approvals/           # /approvals
│   │   ├── letters/             # /letters
│   │   ├── payments/            # /payments
│   │   ├── archives/            # /archives
│   │   ├── reports/             # /reports
│   │   ├── sop/                 # /sop
│   │   ├── notifications/       # /notifications
│   │   ├── users/               # /users
│   │   ├── activity_logs/       # /activity-logs
│   │   └── settings/            # /settings
│   ├── models/                  # Data Layer (Role, User, SystemSetting, ActivityLog)
│   ├── services/                # Business Logic Layer (System diagnostics, Auth service)
│   ├── integrations/            # Adapter IMAP TLS / OAuth 2.0 & Engine Dokumen (Excel/PDF/Word)
│   ├── utils/                   # Format IDR, waktu Asia/Jakarta, decorator RBAC, audit logger
│   ├── templates/               # Jinja2 HTML5 + Tailwind CSS + Alpine.js + Lucide + Chart.js
│   └── static/                  # Custom CSS & JS
├── migrations/                  # Skrip migrasi Alembic (Flask-Migrate)
├── storage/                     # Penyimpanan file lokal (uploads, exports, archives)
├── tests/                       # Suite pengujian otomatis pytest
├── .env.example                 # Contoh environment variables
├── .gitignore
├── PROJECT_CONTEXT.md           # Analisis kebutuhan, arsitektur, dan konteks lengkap proyek
├── DEVELOPMENT_PROGRESS.md      # Catatan progres per tahap
├── requirements.txt             # Daftar dependency Python
└── run.py                       # Entry point lokal & WSGI
```

---

## Persyaratan Sistem

- Python **3.11** atau lebih baru (teruji pada **Python 3.12**)
- `pip` dan `venv`

---

## Instalasi & Menjalankan Secara Lokal (Windows PowerShell)

1. **Buat dan aktifkan virtual environment:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. **Install seluruh dependency:**

```powershell
pip install -r requirements.txt
```

3. **Siapkan file environment (`.env`):**

```powershell
Copy-Item .env.example .env
```

Sesuaikan nilai `SECRET_KEY` dan pengaturan lain di `.env` bila diperlukan. Secara bawaan, mode lokal menggunakan SQLite (`instance/ruang_mitra_dev.db`) dengan zona waktu `Asia/Jakarta` dan mata uang `IDR`.

4. **Jalankan migrasi database dan seeder data demo:**

```powershell
flask --app run.py db upgrade
flask --app run.py seed
```

> Gunakan `flask --app run.py seed --reset` apabila ingin mengisi ulang data demo prototype secara bersih.

5. **Jalankan server lokal:**

```powershell
python run.py
```

Atau menggunakan Flask CLI:

```powershell
flask --app run.py run --debug
```

Akses aplikasi melalui browser di:
- Dashboard: `http://127.0.0.1:5000/`
- Login Shell: `http://127.0.0.1:5000/auth/login`
- Health Check JSON: `http://127.0.0.1:5000/health`

---

## Kompatibilitas PostgreSQL

Untuk beralih dari SQLite ke PostgreSQL pada tahap berikutnya:

1. Pastikan database PostgreSQL telah tersedia.
2. Atur `DATABASE_URL` pada `.env`:

```env
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/ruang_mitra_db
```

3. Jalankan migrasi ke database PostgreSQL:

```powershell
flask --app run.py db upgrade
```

---

## Menjalankan Pengujian Awal

```powershell
pytest -v
```

---

## Dokumentasi Terkait

- [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) — Analisis kebutuhan lengkap, alur bisnis, RBAC, dan arsitektur.
- [DATABASE_DOCUMENTATION.md](DATABASE_DOCUMENTATION.md) — Dokumentasi 27 tabel, Mermaid ERD, status workflow, penomoran otomatis, dan seeder.
- [DEVELOPMENT_PROGRESS.md](DEVELOPMENT_PROGRESS.md) — Log progres setiap tahap pengembangan.
