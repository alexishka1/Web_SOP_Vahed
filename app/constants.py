"""Application-wide domain constants, status workflows, and module metadata for RUANG MITRA."""

from dataclasses import dataclass

ROLE_ADMINISTRATOR = "administrator"
ROLE_STAFF_CORPORATE_STRATEGY = "staff_corporate_strategy"
ROLE_PIMPINAN = "pimpinan"
ROLE_FINANCE = "finance"

SYSTEM_ROLES: tuple[dict[str, str], ...] = (
    {
        "code": ROLE_ADMINISTRATOR,
        "name": "Administrator",
        "description": "Mengelola pengguna, hak akses, konfigurasi sistem, dan master data.",
    },
    {
        "code": ROLE_STAFF_CORPORATE_STRATEGY,
        "name": "Staff Corporate Strategy",
        "description": (
            "Melakukan registrasi proposal, verifikasi dokumen, evaluasi kelayakan, "
            "pengajuan rekomendasi, pembuatan surat, dan pengarsipan."
        ),
    },
    {
        "code": ROLE_PIMPINAN,
        "name": "Pimpinan",
        "description": (
            "Meninjau proposal dan hasil evaluasi, memberikan persetujuan atau penolakan, "
            "menentukan nominal yang disetujui, serta mencatat arahan keputusan."
        ),
    },
    {
        "code": ROLE_FINANCE,
        "name": "Finance",
        "description": (
            "Memeriksa kelengkapan dokumen pembayaran, memverifikasi administrasi, "
            "memperbarui status pembayaran, dan mengunggah bukti pembayaran."
        ),
    },
)

SYSTEM_PERMISSIONS: tuple[dict[str, str], ...] = (
    {"code": "dashboard.view", "name": "Melihat Dashboard", "module": "dashboard"},
    {"code": "proposal.view", "name": "Melihat Proposal", "module": "proposals"},
    {"code": "proposal.create", "name": "Mendaftarkan Proposal", "module": "proposals"},
    {"code": "proposal.verify", "name": "Verifikasi Kelengkapan Proposal", "module": "proposals"},
    {"code": "proposal.archive", "name": "Mengarsipkan Proposal", "module": "archives"},
    {"code": "email.sync", "name": "Sinkronisasi & Verifikasi Email", "module": "email_integration"},
    {"code": "evaluation.manage", "name": "Melakukan Evaluasi Proposal", "module": "evaluations"},
    {"code": "approval.decide", "name": "Memberikan Persetujuan / Penolakan", "module": "approvals"},
    {"code": "letter.manage", "name": "Membuat & Mengirim Surat Balasan", "module": "letters"},
    {"code": "payment.view", "name": "Melihat Administrasi Pembayaran", "module": "payments"},
    {"code": "payment.verify", "name": "Verifikasi & Update Pembayaran", "module": "payments"},
    {"code": "report.export", "name": "Melihat & Ekspor Laporan", "module": "reports"},
    {"code": "sop.view", "name": "Membaca SOP Digital", "module": "sop"},
    {"code": "sop.manage", "name": "Mengelola Konten SOP Digital", "module": "sop"},
    {"code": "user.manage", "name": "Mengelola Pengguna & Hak Akses", "module": "users"},
    {"code": "settings.manage", "name": "Mengelola Pengaturan & Master Data", "module": "settings"},
    {"code": "audit.view", "name": "Melihat Log Aktivitas", "module": "activity_logs"},
)

ROLE_PERMISSION_MATRIX: dict[str, tuple[str, ...]] = {
    ROLE_ADMINISTRATOR: tuple(p["code"] for p in SYSTEM_PERMISSIONS),
    ROLE_STAFF_CORPORATE_STRATEGY: (
        "dashboard.view",
        "proposal.view",
        "proposal.create",
        "proposal.verify",
        "proposal.archive",
        "email.sync",
        "evaluation.manage",
        "letter.manage",
        "payment.view",
        "report.export",
        "sop.view",
    ),
    ROLE_PIMPINAN: (
        "dashboard.view",
        "proposal.view",
        "approval.decide",
        "payment.view",
        "report.export",
        "sop.view",
    ),
    ROLE_FINANCE: (
        "dashboard.view",
        "proposal.view",
        "payment.view",
        "payment.verify",
        "report.export",
        "sop.view",
    ),
}

PROPOSAL_TYPE_SPONSORSHIP = "Sponsorship"
PROPOSAL_TYPE_DONASI = "Donasi"
PROPOSAL_TYPES: tuple[str, ...] = (PROPOSAL_TYPE_SPONSORSHIP, PROPOSAL_TYPE_DONASI)

PROPOSAL_TYPE_PREFIXES: dict[str, str] = {
    PROPOSAL_TYPE_SPONSORSHIP: "SP",
    PROPOSAL_TYPE_DONASI: "DN",
}

INPUT_METHOD_MANUAL = "Manual"
INPUT_METHOD_OTOMATIS = "Otomatis"
INPUT_METHODS: tuple[str, ...] = (INPUT_METHOD_MANUAL, INPUT_METHOD_OTOMATIS)

CHANNEL_DIRECT = "DIRECT"
CHANNEL_EMAIL = "EMAIL"

PAYMENT_ENTITIES: tuple[dict[str, str], ...] = (
    {
        "code": "BUMI",
        "short_name": "BUMI",
        "name": "PT BUMI Resources Tbk",
        "note": "Entitas induk; persyaratan dokumen mengikuti konfigurasi prototype.",
    },
    {
        "code": "KPC",
        "short_name": "KPC",
        "name": "PT Kaltim Prima Coal",
        "note": "Anak usaha; persyaratan dokumen pembayaran dapat berbeda per entitas.",
    },
    {
        "code": "ARUTMIN",
        "short_name": "Arutmin",
        "name": "PT Arutmin Indonesia",
        "note": "Anak usaha; persyaratan dokumen pembayaran dapat berbeda per entitas.",
    },
)

# Canonical 14 internal proposal statuses & Indonesian labels
PROPOSAL_STATUSES: tuple[tuple[str, str], ...] = (
    ("DRAFT", "Draft Registrasi"),
    ("RECEIVED", "Proposal Diterima"),
    ("VERIFICATION", "Verifikasi Kelengkapan"),
    ("INCOMPLETE", "Dokumen Belum Lengkap"),
    ("UNDER_REVIEW", "Evaluasi Kelayakan"),
    ("WAITING_APPROVAL", "Menunggu Persetujuan Pimpinan"),
    ("APPROVED", "Disetujui Pimpinan"),
    ("REJECTED", "Ditolak Pimpinan"),
    ("WAITING_DOCUMENTS", "Menunggu Dokumen Pembayaran"),
    ("PAYMENT_VERIFICATION", "Verifikasi Dokumen Pembayaran"),
    ("PAYMENT_PROCESS", "Proses Pembayaran (Eksternal)"),
    ("PAID", "Pembayaran Dikonfirmasi"),
    ("COMPLETED", "Tindak Lanjut Selesai"),
    ("ARCHIVED", "Diarsipkan"),
)

PROPOSAL_STATUS_LABELS: dict[str, str] = dict(PROPOSAL_STATUSES)
VALID_PROPOSAL_STATUSES: frozenset[str] = frozenset(PROPOSAL_STATUS_LABELS.keys())

PROPOSAL_STATUS_STYLES: dict[str, dict[str, str]] = {
    "DRAFT": {
        "label": "Draft",
        "badge_class": "bg-slate-100 text-slate-700 border-slate-200",
        "dot_class": "bg-slate-500",
    },
    "RECEIVED": {
        "label": "Proposal Masuk",
        "badge_class": "bg-blue-50 text-blue-700 border-blue-200",
        "dot_class": "bg-[#2563EB]",
    },
    "VERIFICATION": {
        "label": "Verifikasi",
        "badge_class": "bg-yellow-50 text-yellow-800 border-yellow-200",
        "dot_class": "bg-yellow-500",
    },
    "INCOMPLETE": {
        "label": "Dokumen Belum Lengkap",
        "badge_class": "bg-orange-50 text-orange-800 border-orange-200",
        "dot_class": "bg-orange-500",
    },
    "UNDER_REVIEW": {
        "label": "Evaluasi",
        "badge_class": "bg-purple-50 text-purple-700 border-purple-200",
        "dot_class": "bg-purple-600",
    },
    "WAITING_APPROVAL": {
        "label": "Menunggu Persetujuan",
        "badge_class": "bg-amber-50 text-amber-800 border-amber-200",
        "dot_class": "bg-[#D97706]",
    },
    "APPROVED": {
        "label": "Disetujui",
        "badge_class": "bg-green-50 text-green-700 border-green-200",
        "dot_class": "bg-[#16A34A]",
    },
    "REJECTED": {
        "label": "Ditolak",
        "badge_class": "bg-red-50 text-red-700 border-red-200",
        "dot_class": "bg-[#DC2626]",
    },
    "WAITING_DOCUMENTS": {
        "label": "Menunggu Dokumen",
        "badge_class": "bg-sky-50 text-sky-700 border-sky-200",
        "dot_class": "bg-sky-600",
    },
    "PAYMENT_VERIFICATION": {
        "label": "Verifikasi Pembayaran",
        "badge_class": "bg-indigo-50 text-indigo-700 border-indigo-200",
        "dot_class": "bg-indigo-600",
    },
    "PAYMENT_PROCESS": {
        "label": "Proses Pembayaran",
        "badge_class": "bg-blue-50 text-blue-700 border-blue-200",
        "dot_class": "bg-[#2563EB]",
    },
    "PAID": {
        "label": "Sudah Dibayar",
        "badge_class": "bg-teal-50 text-[#00776A] border-teal-200",
        "dot_class": "bg-[#00776A]",
    },
    "COMPLETED": {
        "label": "Selesai",
        "badge_class": "bg-green-50 text-green-700 border-green-200",
        "dot_class": "bg-[#16A34A]",
    },
    "ARCHIVED": {
        "label": "Diarsipkan",
        "badge_class": "bg-slate-100 text-slate-600 border-slate-200",
        "dot_class": "bg-slate-400",
    },
}

ALLOWED_STATUS_TRANSITIONS: dict[str, frozenset[str]] = {
    "DRAFT": frozenset({"RECEIVED", "VERIFICATION", "ARCHIVED"}),
    "RECEIVED": frozenset({"VERIFICATION", "INCOMPLETE", "UNDER_REVIEW"}),
    "VERIFICATION": frozenset({"INCOMPLETE", "UNDER_REVIEW", "REJECTED"}),
    "INCOMPLETE": frozenset({"VERIFICATION", "UNDER_REVIEW", "REJECTED", "ARCHIVED"}),
    "UNDER_REVIEW": frozenset({"WAITING_APPROVAL", "INCOMPLETE", "REJECTED"}),
    "WAITING_APPROVAL": frozenset({"APPROVED", "REJECTED", "UNDER_REVIEW"}),
    "APPROVED": frozenset({"WAITING_DOCUMENTS", "PAYMENT_VERIFICATION", "COMPLETED"}),
    "REJECTED": frozenset({"COMPLETED", "ARCHIVED"}),
    "WAITING_DOCUMENTS": frozenset({"PAYMENT_VERIFICATION", "COMPLETED", "ARCHIVED"}),
    "PAYMENT_VERIFICATION": frozenset({"WAITING_DOCUMENTS", "PAYMENT_PROCESS"}),
    "PAYMENT_PROCESS": frozenset({"PAID"}),
    "PAID": frozenset({"COMPLETED", "ARCHIVED"}),
    "COMPLETED": frozenset({"ARCHIVED"}),
    "ARCHIVED": frozenset(),
}


@dataclass(frozen=True)
class ModuleDefinition:
    """Metadata describing one of the 15 functional modules."""

    key: str
    blueprint_name: str
    url_prefix: str
    title: str
    group: str
    icon: str
    target_roles: tuple[str, ...]
    summary: str
    planned_features: tuple[str, ...]


MODULE_REGISTRY: tuple[ModuleDefinition, ...] = (
    ModuleDefinition(
        key="dashboard",
        blueprint_name="dashboard",
        url_prefix="/dashboard",
        title="Dashboard",
        group="Utama",
        icon="layout-dashboard",
        target_roles=("Semua Role",),
        summary="Ringkasan status proposal, distribusi nilai Rupiah, dan pemantauan tindak lanjut.",
        planned_features=(
            "KPI total proposal masuk, diproses, disetujui, dan ditolak",
            "Grafik interaktif Chart.js per status, jalur masuk, dan entitas pembayaran",
            "Daftar antrean prioritas dan pengingat tenggat prototype",
        ),
    ),
    ModuleDefinition(
        key="proposals",
        blueprint_name="proposals",
        url_prefix="/proposals",
        title="Manajemen Proposal",
        group="Pengelolaan Proposal",
        icon="file-text",
        target_roles=("Staff Corporate Strategy", "Pimpinan", "Finance"),
        summary="Basis data terpusat untuk registrasi penyerahan langsung, email manual, dan tracking alur SOP.",
        planned_features=(
            "Nomor registrasi otomatis dengan format SP-YYYY-NNNN / DN-YYYY-NNNN",
            "Unggah scan proposal dan pencatatan lokasi dokumen fisik",
            "Verifikasi kelengkapan dan riwayat perubahan status",
        ),
    ),
    ModuleDefinition(
        key="email_integration",
        blueprint_name="email_integration",
        url_prefix="/email-integration",
        title="Integrasi Email",
        group="Pengelolaan Proposal",
        icon="mail",
        target_roles=("Staff Corporate Strategy", "Administrator"),
        summary="Pengambilan email otomatis dari folder proposal via IMAP TLS / OAuth 2.0 menjadi draft registrasi.",
        planned_features=(
            "Sinkronisasi mailbox folder proposal melalui IMAP TLS",
            "Abstraksi koneksi OAuth 2.0 untuk penyedia email korporat",
            "Tinjauan dan verifikasi draft proposal sebelum diproses",
        ),
    ),
    ModuleDefinition(
        key="evaluations",
        blueprint_name="evaluations",
        url_prefix="/evaluations",
        title="Evaluasi Proposal",
        group="Pengelolaan Proposal",
        icon="clipboard-check",
        target_roles=("Staff Corporate Strategy",),
        summary="Penilaian kelayakan proposal berdasarkan kriteria dan bobot prototype yang terstandarisasi.",
        planned_features=(
            "Formulir evaluasi berbasis kriteria dan bobot konfigurasi prototype",
            "Ringkasan kelayakan dan rekomendasi untuk Pimpinan",
            "Catatan evaluasi terstruktur dan riwayat penilaian",
        ),
    ),
    ModuleDefinition(
        key="approvals",
        blueprint_name="approvals",
        url_prefix="/approvals",
        title="Persetujuan Pimpinan",
        group="Pengelolaan Proposal",
        icon="stamp",
        target_roles=("Pimpinan",),
        summary="Pengambilan keputusan persetujuan atau penolakan serta penetapan nominal disetujui.",
        planned_features=(
            "Antrean proposal dengan ringkasan hasil evaluasi",
            "Keputusan disetujui atau ditolak beserta catatan resmi",
            "Penetapan nominal disetujui dalam format Rupiah (IDR)",
        ),
    ),
    ModuleDefinition(
        key="letters",
        blueprint_name="letters",
        url_prefix="/letters",
        title="Manajemen Surat",
        group="Pengelolaan Proposal",
        icon="file-signature",
        target_roles=("Staff Corporate Strategy",),
        summary="Pembuatan surat persetujuan dan penolakan dengan template konsisten serta konfirmasi pengiriman.",
        planned_features=(
            "Generasi surat resmi berformat konsisten (Word .docx & PDF)",
            "Konfirmasi pengiriman surat penolakan atau konfirmasi penyelenggara",
            "Pelacakan nomor surat keluar",
        ),
    ),
    ModuleDefinition(
        key="payments",
        blueprint_name="payments",
        url_prefix="/payments",
        title="Administrasi Pembayaran",
        group="Keuangan & Arsip",
        icon="landmark",
        target_roles=("Finance", "Staff Corporate Strategy"),
        summary="Monitoring administrasi pembayaran untuk entitas BUMI, KPC, dan Arutmin Indonesia.",
        planned_features=(
            "Ceklis kelengkapan dokumen berbeda per entitas (BUMI, KPC, Arutmin)",
            "Verifikasi administrasi oleh tim Finance",
            "Pembaruan status proses pembayaran eksternal dan unggah bukti bayar",
        ),
    ),
    ModuleDefinition(
        key="archives",
        blueprint_name="archives",
        url_prefix="/archives",
        title="Arsip Dokumen",
        group="Keuangan & Arsip",
        icon="archive",
        target_roles=("Staff Corporate Strategy", "Finance", "Pimpinan"),
        summary="Pengarsipan terstruktur dokumen digital dan indeks lokasi penyimpanan fisik.",
        planned_features=(
            "Pencarian cepat riwayat proposal dan dokumen pendukung",
            "Indeks lemari/rak/map untuk dokumen fisik",
            "Bundling arsip akhir setelah penolakan atau pembayaran selesai",
        ),
    ),
    ModuleDefinition(
        key="reports",
        blueprint_name="reports",
        url_prefix="/reports",
        title="Pelaporan",
        group="Keuangan & Arsip",
        icon="bar-chart-3",
        target_roles=("Staff Corporate Strategy", "Pimpinan", "Finance"),
        summary="Rekapitulasi data proposal dan realisasi nominal sponsorship/donasi dalam Excel dan PDF.",
        planned_features=(
            "Filter laporan berdasarkan periode, status, dan entitas pembayaran",
            "Ekspor spreadsheet terformat dengan OpenPyXL (.xlsx)",
            "Ekspor laporan ringkasan PDF dengan ReportLab (.pdf)",
        ),
    ),
    ModuleDefinition(
        key="sop",
        blueprint_name="sop",
        url_prefix="/sop",
        title="SOP Digital",
        group="Tata Kelola & Panduan",
        icon="book-open",
        target_roles=("Semua Role",),
        summary="Panduan kerja interaktif SOP Sponsorship dan Donasi bagi staf dan peserta magang.",
        planned_features=(
            "Diagram alur proses dari penerimaan hingga pengarsipan",
            "Panduan standar dokumen per jalur masuk dan entitas pembayaran",
            "Referensi instruksi kerja yang tidak bergantung pada ingatan staf",
        ),
    ),
    ModuleDefinition(
        key="notifications",
        blueprint_name="notifications",
        url_prefix="/notifications",
        title="Notifikasi",
        group="Tata Kelola & Panduan",
        icon="bell",
        target_roles=("Semua Role",),
        summary="Pemberitahuan tindak lanjut proposal, pengingat verifikasi draft, dan perubahan status.",
        planned_features=(
            "Notifikasi penugasan lintas peran (Staff, Pimpinan, Finance)",
            "Pengingat keterlambatan tindak lanjut berdasarkan batas prototype",
            "Penandaan notifikasi telah dibaca",
        ),
    ),
    ModuleDefinition(
        key="auth",
        blueprint_name="auth",
        url_prefix="/auth",
        title="Autentikasi",
        group="Administrasi Sistem",
        icon="shield-check",
        target_roles=("Publik / Semua Role",),
        summary="Pengelolaan sesi masuk, keluar, dan keamanan akun pengguna.",
        planned_features=(
            "Login aman dengan password hashing dan proteksi CSRF",
            "Pembaruan kata sandi pengguna",
            "Pencatatan waktu login terakhir",
        ),
    ),
    ModuleDefinition(
        key="users",
        blueprint_name="users",
        url_prefix="/users",
        title="Manajemen Pengguna",
        group="Administrasi Sistem",
        icon="users",
        target_roles=("Administrator",),
        summary="Pengelolaan akun pengguna dan penugasan 4 role akses sistem.",
        planned_features=(
            "Tambah, ubah, aktif/nonaktifkan akun pengguna",
            "Penetapan role (Administrator, Staff Corporate Strategy, Pimpinan, Finance)",
            "Reset kata sandi aman",
        ),
    ),
    ModuleDefinition(
        key="activity_logs",
        blueprint_name="activity_logs",
        url_prefix="/activity-logs",
        title="Log Aktivitas",
        group="Administrasi Sistem",
        icon="history",
        target_roles=("Administrator",),
        summary="Jejak audit (audit trail) seluruh aksi penting dengan stempel waktu Asia/Jakarta.",
        planned_features=(
            "Pelacakan aktor, modul, aksi, target entitas, dan alamat IP",
            "Filter berdasarkan rentang tanggal WIB dan jenis aksi",
            "Integritas log baca-saja untuk akuntabilitas",
        ),
    ),
    ModuleDefinition(
        key="settings",
        blueprint_name="settings",
        url_prefix="/settings",
        title="Pengaturan Sistem",
        group="Administrasi Sistem",
        icon="settings",
        target_roles=("Administrator",),
        summary="Konfigurasi parameter prototype (kriteria evaluasi, tenggat SLA, format nomor, entitas).",
        planned_features=(
            "Pengelolaan parameter kebijakan prototype yang belum disahkan secara permanen",
            "Konfigurasi syarat dokumen per entitas pembayaran",
            "Pengaturan parameter integrasi email non-rahasia",
        ),
    ),
)

MODULE_BY_KEY: dict[str, ModuleDefinition] = {m.key: m for m in MODULE_REGISTRY}

ALL_ROLES: tuple[str, ...] = (
    ROLE_ADMINISTRATOR,
    ROLE_STAFF_CORPORATE_STRATEGY,
    ROLE_PIMPINAN,
    ROLE_FINANCE,
)

SIDEBAR_NAV_GROUPS: tuple[dict[str, object], ...] = (
    {
        "id": "utama",
        "label": "UTAMA",
        "items": (
            {
                "key": "dashboard",
                "title": "Dashboard",
                "endpoint": "dashboard.index",
                "icon": "layout-dashboard",
                "roles": ALL_ROLES,
                "active_keys": ("dashboard",),
            },
        ),
    },
    {
        "id": "manajemen_proposal",
        "label": "MANAJEMEN PROPOSAL",
        "items": (
            {
                "key": "proposals",
                "title": "Semua Proposal",
                "endpoint": "proposals.index",
                "icon": "folder-kanban",
                "roles": ALL_ROLES,
                "active_keys": ("proposals",),
            },
            {
                "key": "proposals_create",
                "title": "Tambah Proposal",
                "endpoint": "proposals.create",
                "icon": "file-plus-2",
                "roles": (ROLE_ADMINISTRATOR, ROLE_STAFF_CORPORATE_STRATEGY),
                "active_keys": ("proposals_create",),
                "children": (
                    {
                        "key": "proposals_create_direct",
                        "title": "Penyerahan Langsung",
                        "endpoint": "proposals.create",
                        "params": {"channel": "direct"},
                    },
                    {
                        "key": "proposals_create_email",
                        "title": "Input Email Manual",
                        "endpoint": "proposals.create",
                        "params": {"channel": "email"},
                    },
                ),
            },
            {
                "key": "email_integration",
                "title": "Kotak Masuk Email",
                "endpoint": "email_integration.index",
                "icon": "inbox",
                "roles": (ROLE_ADMINISTRATOR, ROLE_STAFF_CORPORATE_STRATEGY),
                "active_keys": ("email_integration",),
            },
            {
                "key": "evaluations",
                "title": "Evaluasi Proposal",
                "endpoint": "evaluations.index",
                "icon": "clipboard-check",
                "roles": (ROLE_ADMINISTRATOR, ROLE_STAFF_CORPORATE_STRATEGY, ROLE_PIMPINAN),
                "active_keys": ("evaluations",),
            },
            {
                "key": "approvals",
                "title": "Persetujuan",
                "endpoint": "approvals.index",
                "icon": "stamp",
                "roles": (ROLE_ADMINISTRATOR, ROLE_PIMPINAN, ROLE_STAFF_CORPORATE_STRATEGY),
                "active_keys": ("approvals",),
            },
        ),
    },
    {
        "id": "administrasi",
        "label": "ADMINISTRASI",
        "items": (
            {
                "key": "letters",
                "title": "Surat Balasan",
                "endpoint": "letters.index",
                "icon": "file-signature",
                "roles": (ROLE_ADMINISTRATOR, ROLE_STAFF_CORPORATE_STRATEGY),
                "active_keys": ("letters",),
            },
            {
                "key": "payments",
                "title": "Pembayaran",
                "endpoint": "payments.index",
                "icon": "landmark",
                "roles": (ROLE_ADMINISTRATOR, ROLE_FINANCE, ROLE_STAFF_CORPORATE_STRATEGY, ROLE_PIMPINAN),
                "active_keys": ("payments",),
            },
            {
                "key": "archives",
                "title": "Arsip Dokumen",
                "endpoint": "archives.index",
                "icon": "archive",
                "roles": ALL_ROLES,
                "active_keys": ("archives",),
            },
        ),
    },
    {
        "id": "monitoring",
        "label": "MONITORING",
        "items": (
            {
                "key": "reports",
                "title": "Laporan",
                "endpoint": "reports.index",
                "icon": "bar-chart-3",
                "roles": ALL_ROLES,
                "active_keys": ("reports",),
            },
            {
                "key": "notifications",
                "title": "Notifikasi",
                "endpoint": "notifications.index",
                "icon": "bell",
                "roles": ALL_ROLES,
                "active_keys": ("notifications",),
            },
            {
                "key": "activity_logs",
                "title": "Riwayat Aktivitas",
                "endpoint": "activity_logs.index",
                "icon": "history",
                "roles": (ROLE_ADMINISTRATOR, ROLE_PIMPINAN),
                "active_keys": ("activity_logs",),
            },
        ),
    },
    {
        "id": "panduan",
        "label": "PANDUAN",
        "items": (
            {
                "key": "sop",
                "title": "Pedoman SOP",
                "endpoint": "sop.index",
                "icon": "book-open",
                "roles": ALL_ROLES,
                "active_keys": ("sop",),
            },
            {
                "key": "design_system",
                "title": "Komponen UI",
                "endpoint": "core.design_system",
                "icon": "palette",
                "roles": ALL_ROLES,
                "active_keys": ("design_system",),
            },
        ),
    },
    {
        "id": "pengaturan",
        "label": "PENGATURAN",
        "items": (
            {
                "key": "users",
                "title": "Manajemen Pengguna",
                "endpoint": "users.index",
                "icon": "users",
                "roles": (ROLE_ADMINISTRATOR,),
                "active_keys": ("users",),
            },
            {
                "key": "master_data",
                "title": "Master Data",
                "endpoint": "settings.master_data",
                "icon": "database",
                "roles": (ROLE_ADMINISTRATOR,),
                "active_keys": ("master_data",),
            },
            {
                "key": "settings",
                "title": "Pengaturan Sistem",
                "endpoint": "settings.index",
                "icon": "settings",
                "roles": (ROLE_ADMINISTRATOR,),
                "active_keys": ("settings",),
            },
        ),
    },
)


def get_sidebar_menu_for_role(role_code: str | None = None) -> list[dict[str, object]]:
    """Filter sidebar navigation groups by authenticated user role (or full preview when None)."""
    filtered_groups: list[dict[str, object]] = []
    for group in SIDEBAR_NAV_GROUPS:
        items = group["items"]
        assert isinstance(items, tuple)
        visible_items = [
            item
            for item in items
            if not role_code or role_code in item["roles"]
        ]
        if visible_items:
            filtered_groups.append(
                {
                    "id": group["id"],
                    "label": group["label"],
                    "items": visible_items,
                }
            )
    return filtered_groups
