# DATABASE_DOCUMENTATION.md — RUANG MITRA

> **Aplikasi:** RUANG MITRA — Sponsorship & Donation Management System  
> **Instansi:** PT BUMI Resources Tbk — Divisi Corporate Strategy and President Director Office  
> **ORM & Migrasi:** Flask-SQLAlchemy (SQLAlchemy 2.x) + Flask-Migrate (Alembic)  
> **Target Engine:** SQLite (pengembangan & demo lokal) dan PostgreSQL (produksi / pengembangan lanjut)

---

## 1. Gambaran Umum Arsitektur Basis Data

Basis data **RUANG MITRA** dirancang secara relasional dan ternormalisasi sebanyak **27 tabel** untuk menggantikan pencatatan terpisah berbasis Excel dan pengarsipan manual. Seluruh tabel menerapkan:

- **Primary Key** bertipe `Integer` (`id`) dengan konvensi penamaan eksplisit (`NAMING_CONVENTION` Alembic).
- **Foreign Key & Referential Integrity:**
  - `ON DELETE RESTRICT` untuk referensi master/aktor penting (`roles`, `organizations`, `proposal_channels`, `proposal_categories`, `payment_entities`, `payment_requirements`, `evaluation_criteria`, `users.created_by`, `approver_id`).
  - `ON DELETE CASCADE` untuk detail/anak langsung (`role_permissions`, `email_attachments`, `proposal_documents`, `proposal_status_histories`, `proposal_evaluations`, `evaluation_scores`, `proposal_approvals`, `letters`, `payments`, `payment_documents`, `notifications`).
  - `ON DELETE SET NULL` untuk referensi opsional/jejak historis (`activity_logs.user_id`, `proposals.source_email_id`, `proposals.assigned_staff_id`, `verified_by`, `uploaded_by`).
  - Pada SQLite, `PRAGMA foreign_keys=ON` diaktifkan otomatis pada setiap koneksi di `app/extensions.py` agar perilaku integritas referensial konsisten dengan PostgreSQL.
- **Unique Constraints & Anti-Duplikasi:**
  - `proposals.registration_number` (unik permanen setelah registrasi).
  - `email_messages (mailbox_account, rfc_message_id)` (mencegah duplikasi sinkronisasi email yang sama dari mailbox yang sama).
  - `proposals.source_email_id` (unik 1-ke-1 agar satu email otomatis tidak membentuk lebih dari satu proposal).
  - `role_permissions (role_id, permission_id)`, `evaluation_scores (evaluation_id, criteria_id)`, `payment_requirements (payment_entity_id, document_code)`.
- **Audit & Siklus Hidup Data:**
  - `created_at` dan `updated_at` (`DateTime(timezone=True)`, standar UTC di DB dan dikonversi ke `Asia/Jakarta` WIB di lapisan tampilan).
  - **Soft Delete (`deleted_at`):** Diterapkan pada `users`, `organizations`, `proposals`, `proposal_documents`, `letters`, `payments`, `payment_documents`, dan `sop_documents`.
- **Presisi Finansial & Validasi Nominal:**
  - Seluruh kolom nominal (`requested_amount`, `approved_amount`, `recommended_amount`, `paid_amount`) menggunakan `Numeric(18, 2)` serta dilengkapi `CheckConstraint (>= 0)` dan `@validates` di model.

---

## 2. Entity Relationship Diagram (Mermaid ERD)

```mermaid
erDiagram
    ROLES ||--o{ USERS : "memiliki"
    ROLES ||--o{ ROLE_PERMISSIONS : "diberi"
    PERMISSIONS ||--o{ ROLE_PERMISSIONS : "terhubung"

    ORGANIZATIONS ||--o{ PROPOSALS : "mengajukan"
    PROPOSAL_CHANNELS ||--o{ PROPOSALS : "jalur_masuk"
    PROPOSAL_CATEGORIES ||--o{ PROPOSALS : "kategori"
    EMAIL_MESSAGES ||--o| PROPOSALS : "sumber_otomatis"
    EMAIL_MESSAGES ||--o{ EMAIL_ATTACHMENTS : "memiliki"
    USERS ||--o{ PROPOSALS : "dibuat_atau_ditangani"

    PROPOSALS ||--o{ PROPOSAL_DOCUMENTS : "melampirkan"
    EMAIL_ATTACHMENTS ||--o{ PROPOSAL_DOCUMENTS : "disalin_ke"
    PROPOSALS ||--o{ PROPOSAL_STATUS_HISTORIES : "mencatat_riwayat"

    PROPOSALS ||--o{ PROPOSAL_EVALUATIONS : "dievaluasi"
    PROPOSAL_EVALUATIONS ||--o{ EVALUATION_SCORES : "rincian_skor"
    EVALUATION_CRITERIA ||--o{ EVALUATION_SCORES : "acuan_kriteria"
    PROPOSALS ||--o{ PROPOSAL_APPROVALS : "keputusan"
    PROPOSAL_EVALUATIONS ||--o{ PROPOSAL_APPROVALS : "dasar_evaluasi"

    PROPOSALS ||--o{ LETTERS : "diterbitkan_surat"
    LETTER_TEMPLATES ||--o{ LETTERS : "menggunakan"

    PROPOSALS ||--o{ PAYMENTS : "administrasi_bayar"
    PAYMENT_ENTITIES ||--o{ PAYMENTS : "entitas_pembayar"
    PAYMENT_ENTITIES ||--o{ PAYMENT_REQUIREMENTS : "syarat_dokumen"
    PAYMENTS ||--o{ PAYMENT_DOCUMENTS : "berkas_pembayaran"
    PAYMENT_REQUIREMENTS ||--o{ PAYMENT_DOCUMENTS : "memenuhi_syarat"

    USERS ||--o{ NOTIFICATIONS : "menerima"
    PROPOSALS ||--o{ NOTIFICATIONS : "terkait"

    SOP_CATEGORIES ||--o{ SOP_DOCUMENTS : "mengelompokkan"
    USERS ||--o{ ACTIVITY_LOGS : "pelaku_audit"
```

---

## 3. Kamus 27 Tabel & Relasi Utama

### A. Autentikasi, RBAC, & Audit (4 + 2 Tabel)

| No | Tabel | Model Class | Deskripsi & Kolom Kunci |
|---|---|---|---|
| 1 | `users` | `User` | Akun pengguna (`username`, `full_name`, `email`, `password_hash`, `role_id`, `department`, `phone`, `is_active`, `last_login_at`, `deleted_at`). |
| 2 | `roles` | `Role` | 4 peran utama (`administrator`, `staff_corporate_strategy`, `pimpinan`, `finance`). |
| 3 | `permissions` | `Permission` | Daftar izin granular per modul (`code`, `name`, `module`). |
| 4 | `role_permissions` | `RolePermission` | Tabel penghubung *many-to-many* antara `roles` dan `permissions` (`UNIQUE(role_id, permission_id)`). |
| 26 | `activity_logs` | `ActivityLog` | Audit trail aksi sistem (`user_id`, `module`, `action`, `entity_type`, `entity_id`, `description`, `metadata_json`, `ip_address`, `created_at`). |
| 27 | `system_settings` | `SystemSetting` | Parameter konfigurasi prototype (`sla_*`, `registration_number_format`) dan counter sekuens penomoran (`reg_seq_SP_YYYY`, `reg_seq_DN_YYYY`). |

### B. Master Data & Integrasi Email (5 Tabel)

| No | Tabel | Model Class | Deskripsi & Kolom Kunci |
|---|---|---|---|
| 5 | `organizations` | `Organization` | Data pengusul/mitra eksternal (nama, tipe, kontak PIC, alamat, NPWP, rekening bank, `deleted_at`). |
| 7 | `proposal_channels` | `ProposalChannel` | Jalur penerimaan: `DIRECT` (Penyerahan Langsung) dan `EMAIL` (Email). |
| 8 | `proposal_categories` | `ProposalCategory` | Kategori kegiatan (`PENDIDIKAN`, `KESEHATAN`, `LINGKUNGAN`, `SOSIAL`, `OLAHRAGA`, `UMKM`, `BUDAYA`, `SEMINAR`). |
| 15 | `email_messages` | `EmailMessage` | Email masuk dari folder proposal (`mailbox_account`, `rfc_message_id`, `sender_email`, `subject`, `ingestion_status`). Unik pada `(mailbox_account, rfc_message_id)`. |
| 16 | `email_attachments` | `EmailAttachment` | File lampiran dari email yang diambil (`email_message_id`, `file_name`, `stored_path`, `file_size_bytes`, `checksum_sha256`). |

### C. Pengelolaan Proposal, Evaluasi, & Keputusan (7 Tabel)

| No | Tabel | Model Class | Deskripsi & Kolom Kunci |
|---|---|---|---|
| 6 | `proposals` | `Proposal` | Tabel inti seluruh proposal (29+ kolom termasuk `registration_number`, `proposal_number`, `proposal_type`, `input_method`, `requested_amount`, `approved_amount`, `physical_archive_location`, `source_email_id`, `current_status`, `follow_up_deadline`, `deleted_at`). |
| 9 | `proposal_documents` | `ProposalDocument` | Berkas scan proposal fisik, salinan lampiran email, atau dokumen pendukung (`deleted_at`). |
| 14 | `proposal_status_histories` | `ProposalStatusHistory` | Riwayat kronologis perpindahan status (`previous_status`, `new_status`, `changed_by`, `changed_at`, `notes`). |
| 11 | `evaluation_criteria` | `EvaluationCriterion` | Kriteria & bobot penilaian prototype (`weight_percent`, `max_score`). |
| 10 | `proposal_evaluations` | `ProposalEvaluation` | Hasil evaluasi kelayakan oleh Staff Corporate Strategy (`total_score`, `recommendation`, `recommended_amount`). |
| 12 | `evaluation_scores` | `EvaluationScore` | Rincian nilai per kriteria untuk satu evaluasi (`UNIQUE(evaluation_id, criteria_id)`). |
| 13 | `proposal_approvals` | `ProposalApproval` | Keputusan resmi Pimpinan (`APPROVED` / `REJECTED` / `RETURNED`, `approved_amount`, `decision_notes`, `decided_at`). |

### D. Surat Balasan & Administrasi Pembayaran (6 Tabel)

| No | Tabel | Model Class | Deskripsi & Kolom Kunci |
|---|---|---|---|
| 17 | `letter_templates` | `LetterTemplate` | Template standar surat persetujuan, penolakan, dan permintaan kelengkapan dokumen. |
| 18 | `letters` | `Letter` | Surat keluar bernomor unik (`letter_number`), file `.docx`/`.pdf`, serta status pengiriman dan konfirmasi penyelenggara (`deleted_at`). |
| 19 | `payment_entities` | `PaymentEntity` | Entitas pembayaran resmi: **PT BUMI Resources Tbk (`BUMI`)**, **PT Kaltim Prima Coal (`KPC`)**, dan **PT Arutmin Indonesia (`ARUTMIN`)**. |
| 21 | `payment_requirements` | `PaymentRequirement` | Daftar persyaratan dokumen spesifik per entitas pembayaran yang dikelola Administrator (`UNIQUE(payment_entity_id, document_code)`). |
| 20 | `payments` | `Payment` | Monitoring administrasi pembayaran per proposal dan entitas (`approved_amount`, `paid_amount`, `payment_status`, `verified_by`, `payment_proof_path`, `external_transfer_reference`, `deleted_at`). |
| 22 | `payment_documents` | `PaymentDocument` | Dokumen penagihan yang diunggah dan diverifikasi oleh Finance terhadap `payment_requirements` (`deleted_at`). |

### E. Notifikasi & SOP Digital (3 Tabel)

| No | Tabel | Model Class | Deskripsi & Kolom Kunci |
|---|---|---|---|
| 23 | `notifications` | `Notification` | Notifikasi internal perubahan status, draft email, persetujuan, dan pengingat SLA (`is_read`, `read_at`). |
| 24 | `sop_categories` | `SopCategory` | Pengelompokan panduan SOP Digital. |
| 25 | `sop_documents` | `SopDocument` | Artikel panduan SOP kerja bagi staf & peserta magang (`content_markdown`, `target_role`, `deleted_at`). |

---

## 4. Jalur Penerimaan & Pemisahan Input Email

1. **Penyerahan Langsung (`channel = DIRECT`, `input_method = Manual`):**
   - Diinput manual oleh staf, melampirkan hasil scan (`proposal_documents`), wajib dapat mencatat `physical_archive_location` (lemari/rak/map), serta langsung memperoleh `registration_number`.
2. **Email Manual (`channel = EMAIL`, `input_method = Manual`):**
   - Staf memasukkan metadata proposal secara manual dari email masuk tanpa `source_email_id`.
3. **Email Otomatis (`channel = EMAIL`, `input_method = Otomatis`):**
   - Sinkronisasi email menyimpan record di `email_messages` (unik pada `mailbox_account` + `rfc_message_id`) dan `email_attachments`.
   - Sistem membentuk proposal awal dengan `current_status = 'DRAFT'`, `source_email_id` terhubung 1-ke-1, dan `registration_number = NULL`.
   - Setelah staf memverifikasi draft dan memindahkannya ke `RECEIVED` / `VERIFICATION`, sistem otomatis menerbitkan `registration_number` permanen.

---

## 5. Penomoran Registrasi Otomatis (`SP-YYYY-NNNN` & `DN-YYYY-NNNN`)

Diimplementasikan di `app/services/numbering_service.py`:

- **Prefix:** `SP` untuk `Sponsorship`, `DN` untuk `Donasi` (contoh: `SP-2026-0001`, `DN-2026-0001`).
- **Mekanisme Anti-Duplikasi (Concurrency-Safe):**
  1. Counter per `(prefix, year)` disimpan pada `system_settings` (`reg_seq_SP_2026`, `reg_seq_DN_2026`).
  2. Dalam satu proses Python, akses dilindungi `threading.Lock` per kunci sekuens.
  3. Pada PostgreSQL, baris counter dikunci menggunakan `SELECT ... FOR UPDATE`.
  4. Pada SQLite / engine generik, pembaruan memakai *Optimistic Compare-And-Swap* (`UPDATE ... WHERE setting_value = :expected`) disertai pengecekan `MAX()` pada tabel `proposals` dan *retry* jika terjadi lock sementara.
  5. Kolom `proposals.registration_number` dilindungi oleh `UNIQUE` constraint database serta SQLAlchemy `before_update` listener yang menolak perubahan nomor registrasi setelah ditetapkan.

---

## 6. Status Workflow & Aturan Transisi Valid

| Kode Status | Label Bahasa Indonesia | Transisi Tujuan yang Diizinkan |
|---|---|---|
| `DRAFT` | Draft Registrasi | `RECEIVED`, `VERIFICATION`, `ARCHIVED` |
| `RECEIVED` | Proposal Diterima | `VERIFICATION`, `INCOMPLETE`, `UNDER_REVIEW` |
| `VERIFICATION` | Verifikasi Kelengkapan | `INCOMPLETE`, `UNDER_REVIEW`, `REJECTED` |
| `INCOMPLETE` | Dokumen Belum Lengkap | `VERIFICATION`, `UNDER_REVIEW`, `REJECTED`, `ARCHIVED` |
| `UNDER_REVIEW` | Evaluasi Kelayakan | `WAITING_APPROVAL`, `INCOMPLETE`, `REJECTED` |
| `WAITING_APPROVAL` | Menunggu Persetujuan Pimpinan | `APPROVED`, `REJECTED`, `UNDER_REVIEW` |
| `APPROVED` | Disetujui Pimpinan | `WAITING_DOCUMENTS`, `PAYMENT_VERIFICATION`, `COMPLETED` |
| `REJECTED` | Ditolak Pimpinan | `COMPLETED`, `ARCHIVED` |
| `WAITING_DOCUMENTS` | Menunggu Dokumen Pembayaran | `PAYMENT_VERIFICATION`, `COMPLETED`, `ARCHIVED` |
| `PAYMENT_VERIFICATION` | Verifikasi Dokumen Pembayaran | `WAITING_DOCUMENTS`, `PAYMENT_PROCESS` |
| `PAYMENT_PROCESS` | Proses Pembayaran (Eksternal) | `PAID` |
| `PAID` | Pembayaran Dikonfirmasi | `COMPLETED`, `ARCHIVED` |
| `COMPLETED` | Tindak Lanjut Selesai | `ARCHIVED` |
| `ARCHIVED` | Diarsipkan | *(Status akhir / terminal)* |

Setiap perpindahan status melalui `transition_proposal_status()` di `app/services/proposal_workflow_service.py` memvalidasi transisi, mencatat entri baru di `proposal_status_histories`, serta mencatat jejak audit di `activity_logs`.

---

## 7. Indeks Pencarian Utama

Untuk mendukung performa pencarian cepat pada modul Proposal, Email, Pembayaran, dan Audit:
- `proposals`: `registration_number` (unique), `proposal_number`, `proposal_type`, `event_name`, `received_date`, `event_date`, `sender_email`, `current_status`, `follow_up_deadline`, `deleted_at`, serta indeks komposit `(current_status, deleted_at)`, `(proposal_type, received_date)`, dan `(organization_id, deleted_at)`.
- `organizations`: `name`, `organization_type`, `city`, `email`, `deleted_at`.
- `email_messages`: `(mailbox_account, rfc_message_id)` (unique), `sender_email`, `received_at`, `ingestion_status`.
- `payments`: `payment_reference` (unique), `payment_entity_id`, `payment_status`, `payment_date`, `deleted_at`.
- `activity_logs`: `user_id`, `module`, `action`, `created_at`.

---

## 8. Data Seeder Prototype (`flask --app run.py seed`)

Perintah CLI `flask --app run.py seed` (atau `flask --app run.py seed --reset`) mengisi basis data demo dengan data fiktif realistis berbahasa Indonesia:
- **5 Pengguna:** 1 Administrator, 2 Staff Corporate Strategy, 1 Pimpinan, 1 Finance (password demo prototype: `RuangMitra#2026`).
- **20 Organisasi Fiktif** lintas kota di Indonesia.
- **50 Proposal Dummy** (kombinasi Sponsorship & Donasi, Penyerahan Langsung & Email Manual/Otomatis, seluruh 14 status, rentang nominal Rupiah bervariasi, riwayat status kronologis lengkap, evaluasi, persetujuan, surat, serta administrasi pembayaran lintas entitas **BUMI**, **KPC**, dan **Arutmin**).
