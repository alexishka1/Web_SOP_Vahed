# DESIGN_SYSTEM.md — RUANG MITRA

> **Sistem:** RUANG MITRA — Sponsorship & Donation Management System  
> **Instansi:** PT BUMI Resources Tbk — Divisi Corporate Strategy and President Director Office  
> **Prinsip Visual:** Modern Corporate, Clean, Minimalist, Data-Driven, Bebas Dekorasi Berlebihan

---

## 1. Design Tokens & Palet Warna

Didefinisikan pada CSS custom properties di `app/static/css/app.css` dan diselaraskan dalam konfigurasi Tailwind di `app/templates/layouts/base.html`:

| Token Nama | CSS Variable | Kode Hex | Penggunaan Utama |
|---|---|---|---|
| **Primary Navy** | `--rm-navy-primary` | `#10283D` | Background sidebar utama, header modal/login, angka penekanan |
| **Secondary Navy** | `--rm-navy-secondary` | `#173B54` | Active menu background, hover item sidebar, border dalam sidebar |
| **Primary Teal** | `--rm-teal-primary` | `#00776A` | Primary CTA button, aksen aktif, focus ring, toggle aktif |
| **Teal Hover** | `--rm-teal-hover` | `#006458` | Hover state tombol primer dan tautan utama |
| **Background** | `--rm-bg` | `#F4F7FA` | Kanvas halaman utama, background header tabel |
| **Surface** | `--rm-surface` | `#FFFFFF` | Kartu konten, modal, top navigation, dropdown, input |
| **Primary Text** | `--rm-text-primary` | `#172B3A` | Judul halaman, isi teks, label form, nilai KPI |
| **Secondary Text** | `--rm-text-secondary` | `#64748B` | Subtitle, caption, placeholder, metadata sekunder |
| **Border** | `--rm-border` | `#E2E8F0` | Garis pemisah kartu, input, tabel, dan topbar |
| **Success** | `--rm-success` | `#16A34A` | Status disetujui/selesai, alert sukses, toast berhasil |
| **Warning** | `--rm-warning` | `#D97706` | Status menunggu persetujuan, peringatan SLA |
| **Danger** | `--rm-danger` | `#DC2626` | Status ditolak, error validasi, tombol aksi destruktif |
| **Information** | `--rm-info` | `#2563EB` | Status proposal masuk/proses pembayaran, alert informasi |

---

## 2. Tipografi & Skala Hirarki

Font utama adalah **Plus Jakarta Sans** dengan cadangan **Inter** dan system sans-serif (`-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`).

| Kelas CSS | Elemen | Ukuran | Bobot |
|---|---|---|---|
| `.rm-page-title` | Judul Halaman | `28px–30px` | Bold (`700`) |
| `.rm-section-title` | Judul Bagian | `18px–20px` | Semibold (`600`) |
| `.rm-card-title` | Judul Kartu / Modal | `16px` | Semibold (`600`) |
| `.rm-body-text` | Teks Isi & Form | `14px` | Regular (`400`) |
| `.rm-table-text` | Sel Tabel & Angka | `13px–14px` | Regular / Medium (`tabular-nums`) |
| `.rm-caption` | Keterangan / Waktu | `12px` | Regular (`400`) |

---

## 3. Spacing, Radius, & Responsivitas

- **Sistem Jarak:** Berbasis kelipatan `8px` (`p-4`, `p-6`, `p-8`, `gap-4`, `gap-6`, `space-y-6`).
- **Content Padding:** `24px` (`p-6`) di mobile/tablet dan `32px` (`lg:p-8`) di desktop dengan lebar maksimal kontainer `1440px`.
- **Border Radius:** Kartu & modal `12px–16px` (`--rm-radius-card: 14px`); tombol, input, select `8px` (`--rm-radius-control: 8px`).
- **Transisi Mikro:** `180ms cubic-bezier(0.4, 0, 0.2, 1)` pada hover, toggle, modal, dan collapse sidebar.
- **Target Breakpoint:** Desktop `1440px`, Laptop `1366px`, Tablet `768px`, dan Mobile `375px` (drawer sidebar responsif + tabel `overflow-x-auto`).

---

## 4. Struktur Navigasi (Sidebar & Topbar)

### Sidebar Vertikal (`app/templates/layouts/_sidebar.html`)
- Lebar `264px` (dapat diciutkan menjadi `76px` di desktop; status tersimpan di `localStorage`) dan *slide-over drawer* di mobile.
- Kelompok menu disesuaikan per role (`get_sidebar_menu_for_role` di `app/constants.py`):
  - **UTAMA:** Dashboard
  - **MANAJEMEN PROPOSAL:** Semua Proposal, Tambah Proposal (*expandable submenu*: Penyerahan Langsung & Input Email Manual), Kotak Masuk Email, Evaluasi Proposal, Persetujuan
  - **ADMINISTRASI:** Surat Balasan, Pembayaran, Arsip Dokumen
  - **MONITORING:** Laporan, Notifikasi, Riwayat Aktivitas
  - **PANDUAN:** Pedoman SOP, Komponen UI (`/design-system/`)
  - **PENGATURAN:** Manajemen Pengguna, Master Data, Pengaturan Sistem
- Footer sidebar menampilkan nama pengguna aktif, role, dan tombol keluar/masuk.

### Top Navigation (`app/templates/layouts/_topbar.html`)
- Latar `#FFFFFF` dengan border bawah `#E2E8F0`.
- Memuat tombol drawer mobile, **Breadcrumb**, **Global Search** (pintasan keyboard `/`), **Notification Bell + Counter**, dan **Profile Dropdown** dengan informasi role.

---

## 5. Katalog 31 Komponen UI Reusable (`app/templates/components/`)

Seluruh komponen tersedia sebagai Jinja2 macros yang dapat diimpor per file di modul mana pun:

1. **`buttons.html`:** `btn_primary`, `btn_secondary`, `btn_danger`, `btn_icon` *(mendukung state loading spinner)*.
2. **`forms.html`:** `input_text`, `input_textarea`, `input_select`, `input_searchable_select` *(combobox pencarian Alpine.js)*, `input_date`, `input_currency` *(format Rupiah otomatis)*, `input_file`, `input_dropzone` *(drag & drop)*, `input_checkbox`, `input_radio_group`, `input_toggle` *(role="switch")*.
3. **`data_display.html`:** `stat_card`, `status_badge`, `data_table`, `pagination`, `timeline`, `progress_stepper`, `document_preview`.
4. **`feedback.html`:** `alert_message`, `modal`, `confirm_dialog` *(via `RuangMitraUI.confirm()`)*, `toast_container` *(via `RuangMitraUI.toast()`)*, `loading_skeleton`, `empty_state`, `error_state`.
5. **`navigation.html`:** `breadcrumb`, `tabs`, `filter_panel`.

Halaman interaktif untuk menguji seluruh komponen dapat diakses pada `/design-system/`.

---

## 6. Standar Status Badge

Didefinisikan terpusat pada `PROPOSAL_STATUS_STYLES` di `app/constants.py` dan dirender oleh macro `status_badge(status_code)`:

| Kode Status | Teks Label | Warna Visual |
|---|---|---|
| `DRAFT` | Draft | Abu-abu |
| `RECEIVED` | Proposal Masuk | Biru (`#2563EB`) |
| `VERIFICATION` | Verifikasi | Kuning |
| `INCOMPLETE` | Dokumen Belum Lengkap | Oranye |
| `UNDER_REVIEW` | Evaluasi | Ungu |
| `WAITING_APPROVAL` | Menunggu Persetujuan | Amber (`#D97706`) |
| `APPROVED` | Disetujui | Hijau (`#16A34A`) |
| `REJECTED` | Ditolak | Merah (`#DC2626`) |
| `WAITING_DOCUMENTS` | Menunggu Dokumen | Biru Muda |
| `PAYMENT_VERIFICATION` | Verifikasi Pembayaran | Indigo |
| `PAYMENT_PROCESS` | Proses Pembayaran | Biru (`#2563EB`) |
| `PAID` | Sudah Dibayar | Teal (`#00776A`) |
| `COMPLETED` | Selesai | Hijau (`#16A34A`) |
| `ARCHIVED` | Diarsipkan | Abu-abu |

Seluruh badge selalu menampilkan indikator titik + label teks agar informasi status tetap terbaca tanpa bergantung pada warna saja.

---

## 7. Aksesibilitas Keyboard

- Seluruh tombol, tautan, tab, modal, dialog konfirmasi, dropdown pencarian, dan toggle mendukung navigasi `Tab` dan ring fokus `focus-visible` berwarna Teal (`#00776A`).
- Penekanan tombol `Escape` menutup modal, dialog konfirmasi, drawer mobile, maupun dropdown yang terbuka.
- Penekanan tombol `/` di luar input mengarahkan fokus ke Global Search di topbar.
