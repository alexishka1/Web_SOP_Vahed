"""Realistic Indonesian database seeder for RUANG MITRA demonstration and testing."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import func, select

from app.constants import (
    ROLE_ADMINISTRATOR,
    ROLE_FINANCE,
    ROLE_PERMISSION_MATRIX,
    ROLE_PIMPINAN,
    ROLE_STAFF_CORPORATE_STRATEGY,
    SYSTEM_PERMISSIONS,
    SYSTEM_ROLES,
)
from app.extensions import db
from app.models.auth import Permission, Role, RolePermission, User
from app.models.email_integration import EmailAttachment, EmailMessage
from app.models.evaluation import (
    EvaluationCriterion,
    EvaluationScore,
    ProposalApproval,
    ProposalEvaluation,
)
from app.models.governance import Notification, SopCategory, SopDocument
from app.models.letter import Letter, LetterTemplate
from app.models.master import Organization, ProposalCategory, ProposalChannel
from app.models.payment import (
    Payment,
    PaymentDocument,
    PaymentEntity,
    PaymentRequirement,
)
from app.models.proposal import Proposal, ProposalDocument, ProposalStatusHistory
from app.models.system import ActivityLog, SystemSetting
from app.services.numbering_service import sync_registration_sequence

DEMO_PASSWORD = "RuangMitra#2026"

_FICTIONAL_ORGANIZATIONS: tuple[dict[str, str], ...] = (
    {
        "name": "Yayasan Pendidikan Cahaya Nusantara",
        "type": "Yayasan",
        "city": "Jakarta Selatan",
        "province": "DKI Jakarta",
        "pic": "Ratna Dewi Kartika",
    },
    {
        "name": "Komunitas Peduli Mangrove Kalimantan",
        "type": "Komunitas",
        "city": "Samarinda",
        "province": "Kalimantan Timur",
        "pic": "Muhammad Rizky Fauzan",
    },
    {
        "name": "Universitas Harapan Energi Indonesia",
        "type": "Institusi Pendidikan",
        "city": "Bandung",
        "province": "Jawa Barat",
        "pic": "Dr. Hendri Setiawan",
    },
    {
        "name": "Himpunan Mahasiswa Teknik Pertambangan Nusantara",
        "type": "Organisasi Kemahasiswaan",
        "city": "Yogyakarta",
        "province": "DI Yogyakarta",
        "pic": "Bagas Prakoso",
    },
    {
        "name": "Lembaga Kemanusiaan Mitra Sejahtera",
        "type": "Lembaga Sosial",
        "city": "Jakarta Pusat",
        "province": "DKI Jakarta",
        "pic": "Nadia Kusuma",
    },
    {
        "name": "Forum Pemuda Kreatif Kutai Timur",
        "type": "Komunitas",
        "city": "Sangatta",
        "province": "Kalimantan Timur",
        "pic": "Arif Rahman Hakim",
    },
    {
        "name": "Yayasan Literasi Anak Pesisir",
        "type": "Yayasan",
        "city": "Balikpapan",
        "province": "Kalimantan Timur",
        "pic": "Sari Wahyuni",
    },
    {
        "name": "Asosiasi Penggiat Lingkungan Hijau",
        "type": "Asosiasi",
        "city": "Bogor",
        "province": "Jawa Barat",
        "pic": "Taufik Hidayatullah",
    },
    {
        "name": "Pondok Pesantren Darul Hikmah Banjar",
        "type": "Lembaga Keagamaan",
        "city": "Banjarbaru",
        "province": "Kalimantan Selatan",
        "pic": "Ustadz Ahmad Syafi'i",
    },
    {
        "name": "Ikatan Dokter Muda Peduli Desa",
        "type": "Asosiasi",
        "city": "Surabaya",
        "province": "Jawa Timur",
        "pic": "dr. Putri Ayuningtyas",
    },
    {
        "name": "Yayasan Pemberdayaan UMKM Mandiri",
        "type": "Yayasan",
        "city": "Banjarmasin",
        "province": "Kalimantan Selatan",
        "pic": "Budi Santoso",
    },
    {
        "name": "Komite Olahraga Pelajar Kalimantan Selatan",
        "type": "Organisasi Olahraga",
        "city": "Banjarmasin",
        "province": "Kalimantan Selatan",
        "pic": "Fajar Nugroho",
    },
    {
        "name": "Panti Asuhan Kasih Bunda",
        "type": "Lembaga Sosial",
        "city": "Bekasi",
        "province": "Jawa Barat",
        "pic": "Ibu Sulastri",
    },
    {
        "name": "Institut Riset Energi Berkelanjutan",
        "type": "Institusi Pendidikan",
        "city": "Depok",
        "province": "Jawa Barat",
        "pic": "Prof. Bambang Suryanto",
    },
    {
        "name": "Sanggar Seni Budaya Borneo Lestari",
        "type": "Komunitas",
        "city": "Tenggarong",
        "province": "Kalimantan Timur",
        "pic": "Dayang Melati",
    },
    {
        "name": "Yayasan Air Bersih untuk Negeri",
        "type": "Yayasan",
        "city": "Tangerang Selatan",
        "province": "Banten",
        "pic": "Eko Prasetyo",
    },
    {
        "name": "Forum Jurnalis Ekonomi & Industri",
        "type": "Asosiasi",
        "city": "Jakarta Pusat",
        "province": "DKI Jakarta",
        "pic": "Yuliana Tanoto",
    },
    {
        "name": "Koperasi Tani Sejahtera Asam-Asam",
        "type": "Koperasi",
        "city": "Tanah Laut",
        "province": "Kalimantan Selatan",
        "pic": "Slamet Riyadi",
    },
    {
        "name": "Gerakan Pramuka Peduli Bencana",
        "type": "Komunitas",
        "city": "Semarang",
        "province": "Jawa Tengah",
        "pic": "Agus Salim",
    },
    {
        "name": "Yayasan Beasiswa Prestasi Bangsa",
        "type": "Yayasan",
        "city": "Jakarta Timur",
        "province": "DKI Jakarta",
        "pic": "Lestari Handayani",
    },
)

_DUMMY_EVENT_TITLES: tuple[tuple[str, str, str, int], ...] = (
    ("Beasiswa Pelajar Berprestasi Daerah Binaan", "Donasi", "PENDIDIKAN", 75_000_000),
    ("Seminar Nasional Transisi Energi & Hilirisasi", "Sponsorship", "SEMINAR", 120_000_000),
    ("Bakti Sosial Pengobatan Gratis Warga Pesisir", "Donasi", "KESEHATAN", 45_000_000),
    ("Penanaman 5.000 Bibit Mangrove Pesisir Timur", "Sponsorship", "LINGKUNGAN", 65_000_000),
    ("Olimpiade Sains & Kebumian Mahasiswa Nasional", "Sponsorship", "PENDIDIKAN", 95_000_000),
    ("Bantuan Sarana Perpustakaan Ramah Anak", "Donasi", "PENDIDIKAN", 35_000_000),
    ("Turnamen Sepak Bola Pelajar U-17 Regional", "Sponsorship", "OLAHRAGA", 80_000_000),
    ("Santunan Anak Yatim & Paket Pangan Ramadan", "Donasi", "SOSIAL", 50_000_000),
    ("Pelatihan Kewirausahaan UMKM Olahan Pangan", "Sponsorship", "UMKM", 55_000_000),
    ("Forum Diskusi Keberlanjutan Industri Nasional", "Sponsorship", "SEMINAR", 150_000_000),
    ("Pengadaan Instalasi Air Bersih Desa Binaan", "Donasi", "LINGKUNGAN", 110_000_000),
    ("Festival Seni Budaya Nusantara & Pameran Kriya", "Sponsorship", "BUDAYA", 70_000_000),
    ("Konferensi Teknik Pertambangan Mahasiswa 2026", "Sponsorship", "SEMINAR", 85_000_000),
    ("Renovasi Ruang Kelas & Meubelair Sekolah Dasar", "Donasi", "PENDIDIKAN", 90_000_000),
    ("Program Cek Gizi Balita & Posyandu Terpadu", "Donasi", "KESEHATAN", 30_000_000),
    ("Lomba Lari Amal 10K Peduli Lingkungan", "Sponsorship", "OLAHRAGA", 100_000_000),
    ("Bantuan Tanggap Darurat Logistik Banjir", "Donasi", "SOSIAL", 60_000_000),
    ("Workshop Digitalisasi Pembukuan Koperasi Tani", "Sponsorship", "UMKM", 40_000_000),
    ("Simposium Inovasi Keselamatan Kerja Industri", "Sponsorship", "SEMINAR", 135_000_000),
    ("Peringatan Hari Anak Nasional & Lomba Mewarnai", "Donasi", "SOSIAL", 22_500_000),
    ("Pembangunan Taman Baca Masyarakat Pesisir", "Donasi", "PENDIDIKAN", 42_000_000),
    ("Ekspedisi Konservasi Hutan Tropis Kalimantan", "Sponsorship", "LINGKUNGAN", 125_000_000),
    ("Dukungan Klinik Keliling Layanan Kesehatan Ibu", "Donasi", "KESEHATAN", 85_000_000),
    ("Anugerah Jurnalisme Pembangunan Berkelanjutan", "Sponsorship", "SEMINAR", 175_000_000),
    ("Bantuan Alat Bantu Dengar & Kacamata Pelajar", "Donasi", "KESEHATAN", 28_000_000),
)

_STATUS_PLAN: tuple[str, ...] = (
    # 3 DRAFT (email auto-sync waiting staff verification)
    "DRAFT", "DRAFT", "DRAFT",
    # 4 RECEIVED
    "RECEIVED", "RECEIVED", "RECEIVED", "RECEIVED",
    # 4 VERIFICATION
    "VERIFICATION", "VERIFICATION", "VERIFICATION", "VERIFICATION",
    # 3 INCOMPLETE
    "INCOMPLETE", "INCOMPLETE", "INCOMPLETE",
    # 5 UNDER_REVIEW
    "UNDER_REVIEW", "UNDER_REVIEW", "UNDER_REVIEW", "UNDER_REVIEW", "UNDER_REVIEW",
    # 5 WAITING_APPROVAL
    "WAITING_APPROVAL", "WAITING_APPROVAL", "WAITING_APPROVAL", "WAITING_APPROVAL", "WAITING_APPROVAL",
    # 4 APPROVED
    "APPROVED", "APPROVED", "APPROVED", "APPROVED",
    # 4 REJECTED
    "REJECTED", "REJECTED", "REJECTED", "REJECTED",
    # 3 WAITING_DOCUMENTS
    "WAITING_DOCUMENTS", "WAITING_DOCUMENTS", "WAITING_DOCUMENTS",
    # 3 PAYMENT_VERIFICATION
    "PAYMENT_VERIFICATION", "PAYMENT_VERIFICATION", "PAYMENT_VERIFICATION",
    # 3 PAYMENT_PROCESS
    "PAYMENT_PROCESS", "PAYMENT_PROCESS", "PAYMENT_PROCESS",
    # 3 PAID
    "PAID", "PAID", "PAID",
    # 3 COMPLETED
    "COMPLETED", "COMPLETED", "COMPLETED",
    # 3 ARCHIVED (2 approved-paid archived, 1 rejected archived)
    "ARCHIVED", "ARCHIVED", "ARCHIVED",
)

_STATUS_CHAINS: dict[str, tuple[str, ...]] = {
    "DRAFT": ("DRAFT",),
    "RECEIVED": ("RECEIVED",),
    "VERIFICATION": ("RECEIVED", "VERIFICATION"),
    "INCOMPLETE": ("RECEIVED", "VERIFICATION", "INCOMPLETE"),
    "UNDER_REVIEW": ("RECEIVED", "VERIFICATION", "UNDER_REVIEW"),
    "WAITING_APPROVAL": ("RECEIVED", "VERIFICATION", "UNDER_REVIEW", "WAITING_APPROVAL"),
    "APPROVED": ("RECEIVED", "VERIFICATION", "UNDER_REVIEW", "WAITING_APPROVAL", "APPROVED"),
    "REJECTED": ("RECEIVED", "VERIFICATION", "UNDER_REVIEW", "WAITING_APPROVAL", "REJECTED"),
    "WAITING_DOCUMENTS": (
        "RECEIVED", "VERIFICATION", "UNDER_REVIEW", "WAITING_APPROVAL", "APPROVED", "WAITING_DOCUMENTS",
    ),
    "PAYMENT_VERIFICATION": (
        "RECEIVED", "VERIFICATION", "UNDER_REVIEW", "WAITING_APPROVAL", "APPROVED",
        "WAITING_DOCUMENTS", "PAYMENT_VERIFICATION",
    ),
    "PAYMENT_PROCESS": (
        "RECEIVED", "VERIFICATION", "UNDER_REVIEW", "WAITING_APPROVAL", "APPROVED",
        "WAITING_DOCUMENTS", "PAYMENT_VERIFICATION", "PAYMENT_PROCESS",
    ),
    "PAID": (
        "RECEIVED", "VERIFICATION", "UNDER_REVIEW", "WAITING_APPROVAL", "APPROVED",
        "WAITING_DOCUMENTS", "PAYMENT_VERIFICATION", "PAYMENT_PROCESS", "PAID",
    ),
    "COMPLETED": (
        "RECEIVED", "VERIFICATION", "UNDER_REVIEW", "WAITING_APPROVAL", "APPROVED",
        "WAITING_DOCUMENTS", "PAYMENT_VERIFICATION", "PAYMENT_PROCESS", "PAID", "COMPLETED",
    ),
    "ARCHIVED": (
        "RECEIVED", "VERIFICATION", "UNDER_REVIEW", "WAITING_APPROVAL", "APPROVED",
        "WAITING_DOCUMENTS", "PAYMENT_VERIFICATION", "PAYMENT_PROCESS", "PAID", "COMPLETED", "ARCHIVED",
    ),
}


def _reset_domain_tables() -> None:
    """Clear seeded tables in safe dependency order when reset=True."""
    for model in (
        ActivityLog,
        Notification,
        PaymentDocument,
        Payment,
        PaymentRequirement,
        PaymentEntity,
        Letter,
        LetterTemplate,
        ProposalApproval,
        EvaluationScore,
        ProposalEvaluation,
        EvaluationCriterion,
        ProposalStatusHistory,
        ProposalDocument,
        Proposal,
        EmailAttachment,
        EmailMessage,
        SopDocument,
        SopCategory,
        Organization,
        ProposalCategory,
        ProposalChannel,
        SystemSetting,
        RolePermission,
        Permission,
        User,
        Role,
    ):
        db.session.query(model).delete()
    db.session.flush()


def seed_database(reset: bool = False) -> dict[str, Any]:
    """Populate realistic prototype master data, users, organizations, and 50 proposals."""
    existing_proposals = db.session.scalar(select(func.count(Proposal.id))) or 0
    existing_users = db.session.scalar(select(func.count(User.id))) or 0

    if not reset and (existing_proposals > 0 or existing_users > 0):
        return {
            "skipped": True,
            "reason": "Basis data sudah berisi data; gunakan mode reset untuk mengisi ulang.",
            "users": existing_users,
            "proposals": existing_proposals,
        }

    if reset:
        _reset_domain_tables()

    # 1. Roles, Permissions, RolePermissions
    roles_by_code: dict[str, Role] = {}
    for role_data in SYSTEM_ROLES:
        role = Role(
            code=role_data["code"],
            name=role_data["name"],
            description=role_data["description"],
            is_system=True,
        )
        db.session.add(role)
        roles_by_code[role.code] = role
    db.session.flush()

    perms_by_code: dict[str, Permission] = {}
    for perm_data in SYSTEM_PERMISSIONS:
        perm = Permission(
            code=perm_data["code"],
            name=perm_data["name"],
            module=perm_data["module"],
            description=f"Hak akses modul {perm_data['module']}: {perm_data['name']}.",
        )
        db.session.add(perm)
        perms_by_code[perm.code] = perm
    db.session.flush()

    for role_code, perm_codes in ROLE_PERMISSION_MATRIX.items():
        role = roles_by_code[role_code]
        for perm_code in perm_codes:
            db.session.add(
                RolePermission(role_id=role.id, permission_id=perms_by_code[perm_code].id)
            )

    # 2. Users (1 Admin, 2 Staff Corporate Strategy, 1 Pimpinan, 1 Finance)
    users_spec = [
        ("admin.ruangmitra", "Raden Bagus Prasetyo", "admin.ruangmitra@example.local", ROLE_ADMINISTRATOR, "Corporate Strategy & IT Governance"),
        ("staff.corsec1", "Anindya Putri Maharani", "anindya.putri@example.local", ROLE_STAFF_CORPORATE_STRATEGY, "Corporate Strategy and President Director Office"),
        ("staff.corsec2", "Dimas Arya Pratama", "dimas.arya@example.local", ROLE_STAFF_CORPORATE_STRATEGY, "Corporate Strategy and President Director Office"),
        ("pimpinan.corsec", "Hendra Wijaya Kusuma", "hendra.wijaya@example.local", ROLE_PIMPINAN, "President Director Office"),
        ("finance.treasury", "Siti Rahmawati Hidayat", "siti.rahmawati@example.local", ROLE_FINANCE, "Corporate Finance & Treasury"),
    ]
    users_by_username: dict[str, User] = {}
    for uname, fname, email, rcode, dept in users_spec:
        user = User(
            username=uname,
            full_name=fname,
            email=email,
            role_id=roles_by_code[rcode].id,
            department=dept,
            phone="+62-21-5550-0100",
            is_active=True,
        )
        user.set_password(DEMO_PASSWORD)
        db.session.add(user)
        users_by_username[uname] = user
    db.session.flush()

    admin_user = users_by_username["admin.ruangmitra"]
    staff_users = [users_by_username["staff.corsec1"], users_by_username["staff.corsec2"]]
    leader_user = users_by_username["pimpinan.corsec"]
    finance_user = users_by_username["finance.treasury"]

    # 3. Channels & Categories
    ch_direct = ProposalChannel(
        code="DIRECT",
        name="Penyerahan Langsung",
        description="Proposal diserahkan dalam bentuk dokumen fisik ke kantor divisi.",
        requires_physical_location=True,
    )
    ch_email = ProposalChannel(
        code="EMAIL",
        name="Email",
        description="Proposal diterima melalui email (input manual atau sinkronisasi otomatis).",
        requires_physical_location=False,
    )
    db.session.add_all([ch_direct, ch_email])
    db.session.flush()

    categories_spec = [
        ("PENDIDIKAN", "Pendidikan & Beasiswa", None),
        ("KESEHATAN", "Kesehatan & Kemanusiaan", "Donasi"),
        ("LINGKUNGAN", "Lingkungan & Keberlanjutan", None),
        ("SOSIAL", "Sosial & Kemasyarakatan", "Donasi"),
        ("OLAHRAGA", "Olahraga & Kepemudaan", "Sponsorship"),
        ("UMKM", "Pemberdayaan Ekonomi & UMKM", None),
        ("BUDAYA", "Budaya & Keagamaan", None),
        ("SEMINAR", "Seminar, Forum & Konferensi", "Sponsorship"),
    ]
    categories_by_code: dict[str, ProposalCategory] = {}
    for code, name, ptype in categories_spec:
        cat = ProposalCategory(code=code, name=name, proposal_type=ptype, is_active=True)
        db.session.add(cat)
        categories_by_code[code] = cat
    db.session.flush()

    # 4. Payment Entities & Entity-Specific Requirements
    entities_spec = [
        (
            "BUMI",
            "PT BUMI Resources Tbk",
            "BUMI",
            "Entitas induk untuk program sponsorship dan donasi korporat tingkat grup.",
            [
                ("BUMI_SURAT_MOHON", "Surat Permohonan Pencairan Dana", True),
                ("BUMI_SURAT_SETUJU", "Salinan Surat Persetujuan Resmi", True),
                ("BUMI_INVOICE", "Invoice / Kwitansi Resmi Bermeterai", True),
                ("BUMI_NPWP", "Salinan NPWP / Surat Keterangan Terdaftar", True),
                ("BUMI_REKENING", "Salinan Halaman Depan Rekening Bank", True),
                ("BUMI_PROPOSAL_RAB", "Proposal & Rincian Anggaran Terverifikasi", True),
            ],
        ),
        (
            "KPC",
            "PT Kaltim Prima Coal",
            "KPC",
            "Entitas anak usaha untuk program kemitraan wilayah Kalimantan Timur dan nasional.",
            [
                ("KPC_FORM_BAYAR", "Formulir Permintaan Pembayaran Mitra KPC", True),
                ("KPC_PAKTA_INTEGRITAS", "Pakta Integritas Kemitraan", True),
                ("KPC_INVOICE_KWITANSI", "Invoice & Kwitansi Asli Bermeterai", True),
                ("KPC_NPWP_DOMISILI", "Salinan NPWP & Surat Keterangan Domisili", True),
                ("KPC_REF_BANK", "Surat Referensi / Validasi Rekening Bank", True),
            ],
        ),
        (
            "ARUTMIN",
            "PT Arutmin Indonesia",
            "Arutmin",
            "Entitas anak usaha untuk dukungan program sosial dan kemitraan Kalimantan Selatan dan nasional.",
            [
                ("ARU_MEMO_BAYAR", "Memo Pengajuan Administrasi Pembayaran", True),
                ("ARU_KWITANSI", "Kwitansi Bermeterai Cukup", True),
                ("ARU_RAB_FINAL", "Rincian Penggunaan Dana / RAB Final", True),
                ("ARU_NPWP_PIC", "Salinan NPWP Organisasi & Identitas PIC", True),
                ("ARU_BUKU_REK", "Salinan Rekening Bank Atas Nama Lembaga", True),
            ],
        ),
    ]
    entities_list: list[PaymentEntity] = []
    requirements_by_entity: dict[int, list[PaymentRequirement]] = {}
    for code, name, short_name, desc, reqs in entities_spec:
        entity = PaymentEntity(code=code, name=name, short_name=short_name, description=desc)
        db.session.add(entity)
        db.session.flush()
        entities_list.append(entity)
        req_objs: list[PaymentRequirement] = []
        for idx, (doc_code, doc_name, mandatory) in enumerate(reqs, start=1):
            req = PaymentRequirement(
                payment_entity_id=entity.id,
                document_code=doc_code,
                document_name=doc_name,
                is_mandatory=mandatory,
                display_order=idx,
                is_prototype_config=True,
                is_active=True,
            )
            db.session.add(req)
            req_objs.append(req)
        db.session.flush()
        requirements_by_entity[entity.id] = req_objs

    # 5. Evaluation Criteria (Prototype Config)
    criteria_spec = [
        ("KESELARASAN_STRATEGIS", "Keselarasan Strategis & Reputasi Perusahaan", 25),
        ("DAMPAK_SOSIAL", "Dampak Sosial & Manfaat Masyarakat", 25),
        ("KREDIBILITAS_MITRA", "Kredibilitas & Rekam Jejak Penyelenggara", 20),
        ("KELAYAKAN_ANGGARAN", "Kewajaran & Transparansi Rencana Anggaran", 15),
        ("NILAI_KEMITRAAN", "Eksposur & Nilai Tambah Kemitraan", 15),
    ]
    criteria_list: list[EvaluationCriterion] = []
    for idx, (code, name, weight) in enumerate(criteria_spec, start=1):
        crit = EvaluationCriterion(
            code=code,
            name=name,
            description=f"Kriteria evaluasi prototype dengan bobot {weight}%.",
            weight_percent=Decimal(str(weight)),
            max_score=100,
            display_order=idx,
            is_prototype_config=True,
        )
        db.session.add(crit)
        criteria_list.append(crit)
    db.session.flush()

    # 6. Letter Templates & Digital SOP
    tpl_approval = LetterTemplate(
        code="TPL_APPROVAL",
        name="Template Surat Persetujuan Sponsorship / Donasi",
        letter_type="APPROVAL",
        subject_template="Persetujuan Permohonan {{proposal_type}} — {{event_name}}",
        body_template=(
            "Dengan hormat,\n\nMenindaklanjuti proposal {{event_name}} (No. Reg: {{registration_number}}), "
            "dengan ini PT BUMI Resources Tbk menyetujui dukungan sebesar {{approved_amount}}.\n\nHormat kami."
        ),
    )
    tpl_rejection = LetterTemplate(
        code="TPL_REJECTION",
        name="Template Surat Penolakan Proposal",
        letter_type="REJECTION",
        subject_template="Tanggapan Permohonan {{proposal_type}} — {{event_name}}",
        body_template=(
            "Dengan hormat,\n\nTerima kasih atas pengajuan proposal {{event_name}} "
            "(No. Reg: {{registration_number}}). Untuk periode saat ini permohonan belum dapat kami penuhi.\n\nHormat kami."
        ),
    )
    tpl_clarification = LetterTemplate(
        code="TPL_CLARIFICATION",
        name="Template Permintaan Kelengkapan Dokumen",
        letter_type="CLARIFICATION",
        subject_template="Permintaan Kelengkapan Dokumen — {{registration_number}}",
        body_template="Mohon melengkapi dokumen pendukung proposal untuk proses verifikasi lebih lanjut.",
    )
    db.session.add_all([tpl_approval, tpl_rejection, tpl_clarification])
    db.session.flush()

    sop_cat_intake = SopCategory(code="SOP_PENERIMAAN", name="Penerimaan & Registrasi", display_order=1)
    sop_cat_eval = SopCategory(code="SOP_EVALUASI", name="Verifikasi, Evaluasi & Persetujuan", display_order=2)
    sop_cat_pay = SopCategory(code="SOP_BAYAR_ARSIP", name="Pembayaran & Pengarsipan", display_order=3)
    db.session.add_all([sop_cat_intake, sop_cat_eval, sop_cat_pay])
    db.session.flush()

    db.session.add_all([
        SopDocument(
            category_id=sop_cat_intake.id,
            code="SOP-01",
            title="Panduan Penerimaan Proposal Jalur Langsung (Fisik)",
            target_role="Staff Corporate Strategy",
            summary="Langkah registrasi, pemindaian dokumen, pencatatan lokasi fisik, dan penomoran otomatis.",
            content_markdown="1. Terima berkas fisik.\n2. Pindai proposal ke PDF.\n3. Catat kode lemari/rak/map.\n4. Simpan registrasi.",
            created_by=admin_user.id,
        ),
        SopDocument(
            category_id=sop_cat_intake.id,
            code="SOP-02",
            title="Panduan Penerimaan Proposal Jalur Email (Manual & Otomatis)",
            target_role="Staff Corporate Strategy",
            summary="Verifikasi draft hasil sinkronisasi IMAP TLS sebelum masuk ke antrean evaluasi.",
            content_markdown="1. Periksa draft dari folder email proposal.\n2. Validasi pengirim & lampiran.\n3. Konfirmasi registrasi.",
            created_by=admin_user.id,
        ),
        SopDocument(
            category_id=sop_cat_eval.id,
            code="SOP-03",
            title="Standar Verifikasi Kelengkapan & Evaluasi Kelayakan",
            target_role="Staff Corporate Strategy & Pimpinan",
            summary="Penggunaan 5 kriteria evaluasi prototype dan pengajuan rekomendasi kepada Pimpinan.",
            content_markdown="1. Periksa kelengkapan berkas.\n2. Beri skor pada 5 kriteria prototype.\n3. Ajukan ke Pimpinan.",
            created_by=admin_user.id,
        ),
        SopDocument(
            category_id=sop_cat_pay.id,
            code="SOP-04",
            title="Administrasi Pembayaran Lintas Entitas (BUMI, KPC, Arutmin)",
            target_role="Finance & Staff Corporate Strategy",
            summary="Verifikasi dokumen persyaratan pembayaran per entitas dan konfirmasi pembayaran eksternal.",
            content_markdown="1. Tentukan entitas pembayar.\n2. Lengkapi dokumen sesuai daftar entitas.\n3. Finance memverifikasi & unggah bukti.",
            created_by=admin_user.id,
        ),
    ])

    # 7. Prototype System Settings
    db.session.add_all([
        SystemSetting(
            setting_key="sla_verification_days",
            setting_value="3",
            value_type="int",
            category="sla",
            label="Tenggat Verifikasi Kelengkapan (Hari Kerja)",
            description="Konfigurasi prototype batas waktu verifikasi awal.",
            is_prototype_config=True,
        ),
        SystemSetting(
            setting_key="sla_evaluation_days",
            setting_value="5",
            value_type="int",
            category="sla",
            label="Tenggat Evaluasi Proposal (Hari Kerja)",
            description="Konfigurasi prototype batas waktu evaluasi sebelum diajukan ke Pimpinan.",
            is_prototype_config=True,
        ),
        SystemSetting(
            setting_key="sla_payment_docs_days",
            setting_value="14",
            value_type="int",
            category="sla",
            label="Batas Pengumpulan Dokumen Pembayaran (Hari)",
            description="Konfigurasi prototype tenggat penyerahan dokumen penagihan oleh mitra.",
            is_prototype_config=True,
        ),
        SystemSetting(
            setting_key="registration_number_format",
            setting_value="{PREFIX}-{YEAR}-{SEQ:04d}",
            value_type="string",
            category="numbering",
            label="Format Nomor Registrasi Otomatis",
            description="SP untuk Sponsorship dan DN untuk Donasi.",
            is_prototype_config=True,
        ),
    ])

    # 8. 20 Fictional Organizations
    organizations: list[Organization] = []
    for idx, org_spec in enumerate(_FICTIONAL_ORGANIZATIONS, start=1):
        slug = org_spec["name"].lower().split()[1] if len(org_spec["name"].split()) > 1 else "mitra"
        org = Organization(
            name=org_spec["name"],
            organization_type=org_spec["type"],
            email=f"sekretariat.{idx:02d}.{slug}@mitra-fiktif.example.local",
            phone=f"021-700{idx:04d}",
            address=f"Jl. Kemitraan Raya No. {10 + idx}, {org_spec['city']}",
            city=org_spec["city"],
            province=org_spec["province"],
            pic_name=org_spec["pic"],
            pic_phone=f"0812-9000-{idx:04d}",
            pic_email=f"pic.{idx:02d}@mitra-fiktif.example.local",
            npwp=f"01.234.567.{idx % 10}-{idx:03d}.000",
            bank_name=("Bank Mandiri", "BCA", "BNI", "BRI")[idx % 4],
            bank_account_number=f"12000{idx:08d}",
            bank_account_holder=org_spec["name"],
            is_active=True,
        )
        db.session.add(org)
        organizations.append(org)
    db.session.flush()

    # 9. Seed Email Messages (15 messages: 10 linked to auto-sync proposals, 5 pending review)
    base_dt = datetime(2026, 9, 1, 9, 0, tzinfo=timezone.utc)
    email_messages: list[EmailMessage] = []
    for idx in range(1, 16):
        org = organizations[(idx - 1) % len(organizations)]
        evt_title, _ptype, _cat, _amt = _DUMMY_EVENT_TITLES[(idx - 1) % len(_DUMMY_EVENT_TITLES)]
        is_pending = idx > 10
        msg = EmailMessage(
            mailbox_account="proposal.corsec@example.local",
            folder_name="INBOX/Proposal",
            message_uid=f"UID-2026-{idx:05d}",
            rfc_message_id=f"<proposal-2026-{idx:04d}@mitra-fiktif.example.local>",
            sender_name=org.pic_name,
            sender_email=org.pic_email or f"pengirim{idx}@example.local",
            subject=f"Permohonan Dukungan {evt_title} - {org.name}",
            body_text=(
                f"Kepada Yth. Divisi Corporate Strategy PT BUMI Resources Tbk,\n\n"
                f"Bersama ini kami dari {org.name} mengajukan proposal kegiatan {evt_title}."
            ),
            received_at=base_dt + timedelta(days=idx * 3, hours=idx % 6),
            ingestion_status="PENDING_REVIEW" if is_pending else "VERIFIED",
            has_attachments=True,
            processed_by=None if is_pending else staff_users[idx % 2].id,
            processed_at=None if is_pending else (base_dt + timedelta(days=idx * 3, hours=8)),
        )
        db.session.add(msg)
        db.session.flush()
        db.session.add(
            EmailAttachment(
                email_message_id=msg.id,
                file_name=f"Proposal_{idx:02d}.pdf",
                stored_path=f"storage/uploads/email_sync/2026/Proposal_{idx:02d}.pdf",
                content_type="application/pdf",
                file_size_bytes=512_000 + (idx * 24_500),
                checksum_sha256=f"{idx:064x}",
            )
        )
        email_messages.append(msg)
    db.session.flush()

    # 10. 50 Dummy Proposals spanning all 14 statuses, both types, both channels, and 3 payment entities
    sp_counter = 0
    dn_counter = 0
    payment_counter = 0
    letter_counter = 0
    proposals: list[Proposal] = []

    for idx, target_status in enumerate(_STATUS_PLAN, start=1):
        org = organizations[(idx - 1) % len(organizations)]
        evt_title, ptype, cat_code, base_amt = _DUMMY_EVENT_TITLES[(idx - 1) % len(_DUMMY_EVENT_TITLES)]
        if idx > 25:
            evt_title = f"{evt_title} Tahap II ({org.city})"

        # Determine channel & input_method:
        # idx 1..3 (DRAFT) and idx 4..10 -> Email Otomatis linked to email_messages[0..9]
        # idx 11..22 -> Email Manual
        # idx 23..50 -> Penyerahan Langsung (Manual)
        source_email: EmailMessage | None = None
        if idx <= 10:
            channel = ch_email
            input_method = "Otomatis"
            source_email = email_messages[idx - 1]
            if target_status == "DRAFT":
                source_email.ingestion_status = "CONVERTED_TO_DRAFT"
        elif idx <= 22:
            channel = ch_email
            input_method = "Manual"
        else:
            channel = ch_direct
            input_method = "Manual"

        # Assign sequential SP / DN numbers for non-DRAFT proposals
        reg_number: str | None = None
        if target_status != "DRAFT":
            if ptype == "Sponsorship":
                sp_counter += 1
                reg_number = f"SP-2026-{sp_counter:04d}"
            else:
                dn_counter += 1
                reg_number = f"DN-2026-{dn_counter:04d}"

        requested_amt = Decimal(str(base_amt + ((idx % 5) * 5_000_000)))
        received_dt = date(2026, 9, 1) + timedelta(days=idx * 2)
        event_dt = received_dt + timedelta(days=30 + (idx % 30))
        assigned_staff = staff_users[idx % 2]

        approved_amt: Decimal | None = None
        if target_status in {
            "APPROVED",
            "WAITING_DOCUMENTS",
            "PAYMENT_VERIFICATION",
            "PAYMENT_PROCESS",
            "PAID",
            "COMPLETED",
        } or (target_status == "ARCHIVED" and idx != 50):
            # Vary between full approval and partial approval (80% of requested)
            approved_amt = (
                requested_amt
                if idx % 2 == 0
                else (requested_amt * Decimal("0.80")).quantize(Decimal("1"))
            )

        physical_loc = (
            f"Lemari A-{(idx % 3) + 1} / Rak {(idx % 4) + 1} / Map {idx:03d}"
            if channel.code == "DIRECT"
            else None
        )

        proposal = Proposal(
            registration_number=reg_number,
            proposal_number=f"{idx:03d}/EXT-PROP/IX/2026",
            proposal_type=ptype,
            organization_id=org.id,
            event_name=evt_title,
            event_description=(
                f"Pengajuan {ptype.lower()} oleh {org.name} untuk kegiatan {evt_title} "
                f"di {org.city}, {org.province}."
            ),
            event_category_id=categories_by_code[cat_code].id,
            event_location=f"{org.city}, {org.province}",
            event_date=event_dt,
            received_date=received_dt,
            received_channel_id=channel.id,
            input_method=input_method,
            sender_name=org.pic_name or f"Pengirim {idx}",
            sender_email=org.pic_email,
            contact_person=org.pic_name,
            contact_phone=org.pic_phone,
            requested_amount=requested_amt,
            approved_amount=approved_amt,
            physical_archive_location=physical_loc,
            source_email_id=source_email.id if source_email else None,
            assigned_staff_id=assigned_staff.id,
            current_status=target_status,
            follow_up_deadline=received_dt + timedelta(days=7),
            notes=f"Catatan administratif dummy proposal #{idx:02d}.",
            created_by=assigned_staff.id,
        )
        db.session.add(proposal)
        db.session.flush()
        proposals.append(proposal)

        # Build coherent status history chain
        # Special case: idx == 50 is an ARCHIVED proposal that came from REJECTED path
        chain = _STATUS_CHAINS[target_status]
        if target_status == "ARCHIVED" and idx == 50:
            chain = (
                "RECEIVED", "VERIFICATION", "UNDER_REVIEW", "WAITING_APPROVAL",
                "REJECTED", "COMPLETED", "ARCHIVED",
            )

        prev_status: str | None = None
        for step_idx, status_step in enumerate(chain):
            actor = assigned_staff
            if status_step in {"APPROVED", "REJECTED"}:
                actor = leader_user
            elif status_step in {"PAYMENT_VERIFICATION", "PAYMENT_PROCESS", "PAID"}:
                actor = finance_user

            db.session.add(
                ProposalStatusHistory(
                    proposal_id=proposal.id,
                    previous_status=prev_status,
                    new_status=status_step,
                    changed_by=actor.id,
                    changed_at=datetime.combine(
                        received_dt, datetime.min.time(), tzinfo=timezone.utc
                    )
                    + timedelta(days=step_idx, hours=9),
                    notes=f"Perubahan status ke {status_step} (data dummy).",
                )
            )
            prev_status = status_step

        # Attach proposal scan / supporting doc for VERIFICATION+
        if target_status != "DRAFT":
            db.session.add(
                ProposalDocument(
                    proposal_id=proposal.id,
                    document_type="EMAIL_ATTACHMENT" if channel.code == "EMAIL" else "PROPOSAL_SCAN",
                    title=f"Dokumen Proposal {proposal.registration_number}",
                    file_name=f"{proposal.registration_number}_berkas.pdf",
                    stored_path=f"storage/uploads/proposals/{proposal.registration_number}.pdf",
                    mime_type="application/pdf",
                    file_size_bytes=845_000 + (idx * 10_000),
                    is_verified=target_status not in {"RECEIVED", "INCOMPLETE"},
                    uploaded_by=assigned_staff.id,
                )
            )

        # Attach evaluation + criterion scores for UNDER_REVIEW+
        latest_eval: ProposalEvaluation | None = None
        if any(
            s in chain
            for s in ("UNDER_REVIEW", "WAITING_APPROVAL", "APPROVED", "REJECTED")
        ):
            is_rejected_path = "REJECTED" in chain
            base_score = Decimal("62.00") if is_rejected_path else Decimal("84.00")
            rec_code = "NOT_RECOMMENDED" if is_rejected_path else "RECOMMENDED"
            latest_eval = ProposalEvaluation(
                proposal_id=proposal.id,
                evaluator_id=assigned_staff.id,
                total_score=base_score,
                recommendation=rec_code,
                recommended_amount=Decimal("0.00") if is_rejected_path else (approved_amt or requested_amt),
                summary_notes=(
                    "Belum memenuhi prioritas kriteria prototype periode ini."
                    if is_rejected_path
                    else "Layak dipertimbangkan sesuai kriteria evaluasi prototype."
                ),
                evaluated_at=datetime.combine(
                    received_dt + timedelta(days=2), datetime.min.time(), tzinfo=timezone.utc
                )
                + timedelta(hours=11),
                is_final=True,
            )
            db.session.add(latest_eval)
            db.session.flush()

            for crit in criteria_list:
                raw_sc = Decimal("62.00") if is_rejected_path else Decimal("84.00")
                weighted = (raw_sc * crit.weight_percent / Decimal("100")).quantize(Decimal("0.01"))
                db.session.add(
                    EvaluationScore(
                        evaluation_id=latest_eval.id,
                        criteria_id=crit.id,
                        score=raw_sc,
                        weighted_score=weighted,
                    )
                )

        # Attach Leadership Approval + Letter for APPROVED / REJECTED branch
        if "APPROVED" in chain or "REJECTED" in chain:
            is_approved = "APPROVED" in chain
            decision = "APPROVED" if is_approved else "REJECTED"
            db.session.add(
                ProposalApproval(
                    proposal_id=proposal.id,
                    evaluation_id=latest_eval.id if latest_eval else None,
                    approver_id=leader_user.id,
                    decision=decision,
                    approved_amount=approved_amt if is_approved else Decimal("0.00"),
                    decision_notes=(
                        "Disetujui sesuai rekomendasi evaluasi dan ketersediaan alokasi."
                        if is_approved
                        else "Belum dapat disetujui pada periode berjalan."
                    ),
                    decided_at=datetime.combine(
                        received_dt + timedelta(days=4), datetime.min.time(), tzinfo=timezone.utc
                    )
                    + timedelta(hours=14),
                )
            )

            letter_counter += 1
            tpl = tpl_approval if is_approved else tpl_rejection
            letter_type = "APPROVAL" if is_approved else "REJECTION"
            deliv_status = "CONFIRMED_BY_ORGANIZER" if target_status not in {"APPROVED", "REJECTED"} else "SENT"
            db.session.add(
                Letter(
                    proposal_id=proposal.id,
                    template_id=tpl.id,
                    letter_number=f"{letter_counter:03d}/CS-PDO/BUMI/IX/2026",
                    letter_type=letter_type,
                    letter_date=received_dt + timedelta(days=5),
                    recipient_name=org.pic_name or org.name,
                    recipient_organization=org.name,
                    subject=f"{'Persetujuan' if is_approved else 'Tanggapan'} {proposal.event_name}",
                    body_content=f"Surat resmi {letter_type.lower()} untuk proposal {proposal.registration_number}.",
                    delivery_status=deliv_status,
                    sent_at=datetime.combine(
                        received_dt + timedelta(days=5), datetime.min.time(), tzinfo=timezone.utc
                    )
                    + timedelta(hours=16),
                    delivery_method="Email",
                    created_by=assigned_staff.id,
                )
            )

        # Attach Payment & PaymentDocuments across BUMI, KPC, ARUTMIN for post-approval payment stages
        if any(
            s in chain
            for s in (
                "WAITING_DOCUMENTS",
                "PAYMENT_VERIFICATION",
                "PAYMENT_PROCESS",
                "PAID",
            )
        ):
            payment_counter += 1
            entity = entities_list[(payment_counter - 1) % len(entities_list)]
            pay_status_map = {
                "WAITING_DOCUMENTS": "WAITING_DOCUMENTS",
                "PAYMENT_VERIFICATION": "VERIFICATION",
                "PAYMENT_PROCESS": "PAYMENT_PROCESS",
                "PAID": "PAID",
                "COMPLETED": "CONFIRMED",
                "ARCHIVED": "CONFIRMED",
            }
            p_status = pay_status_map.get(target_status, "WAITING_DOCUMENTS")
            is_paid = p_status in {"PAID", "CONFIRMED"}
            is_verified = p_status in {"PAYMENT_PROCESS", "PAID", "CONFIRMED"}

            payment = Payment(
                proposal_id=proposal.id,
                payment_entity_id=entity.id,
                payment_reference=f"PAY-{entity.code}-2026-{payment_counter:04d}",
                approved_amount=approved_amt or requested_amt,
                paid_amount=(approved_amt or requested_amt) if is_paid else None,
                payment_status=p_status,
                beneficiary_name=org.bank_account_holder or org.name,
                beneficiary_bank=org.bank_name,
                beneficiary_account=org.bank_account_number,
                docs_submitted_at=(
                    datetime.combine(received_dt + timedelta(days=7), datetime.min.time(), tzinfo=timezone.utc)
                    if target_status != "WAITING_DOCUMENTS"
                    else None
                ),
                verified_by=finance_user.id if is_verified else None,
                verified_at=(
                    datetime.combine(received_dt + timedelta(days=8), datetime.min.time(), tzinfo=timezone.utc)
                    if is_verified
                    else None
                ),
                payment_date=(received_dt + timedelta(days=10)) if is_paid else None,
                payment_proof_path=(
                    f"storage/uploads/payments/{entity.code}_{payment_counter:04d}_bukti.pdf"
                    if is_paid
                    else None
                ),
                external_transfer_reference=(
                    f"TRF-EXT-{entity.code}-{payment_counter:05d}" if is_paid else None
                ),
                finance_notes=f"Monitoring administrasi pembayaran melalui {entity.name}.",
                created_by=assigned_staff.id,
            )
            db.session.add(payment)
            db.session.flush()

            # Create payment documents matching entity requirements
            ent_reqs = requirements_by_entity[entity.id]
            docs_to_attach = ent_reqs[:2] if target_status == "WAITING_DOCUMENTS" else ent_reqs
            for req in docs_to_attach:
                doc_ver_status = "VERIFIED" if is_verified else "PENDING"
                db.session.add(
                    PaymentDocument(
                        payment_id=payment.id,
                        requirement_id=req.id,
                        document_title=req.document_name,
                        file_name=f"{req.document_code}_{payment.id}.pdf",
                        stored_path=f"storage/uploads/payment_docs/{req.document_code}_{payment.id}.pdf",
                        mime_type="application/pdf",
                        file_size_bytes=320_000,
                        verification_status=doc_ver_status,
                        verified_by=finance_user.id if is_verified else None,
                        verified_at=(
                            datetime.combine(received_dt + timedelta(days=8), datetime.min.time(), tzinfo=timezone.utc)
                            if is_verified
                            else None
                        ),
                        uploaded_by=assigned_staff.id,
                    )
                )

    db.session.flush()

    # 11. Sync automatic numbering counters with seeded SP/DN sequences
    sync_registration_sequence("Sponsorship", 2026, session=db.session)
    sync_registration_sequence("Donasi", 2026, session=db.session)

    # 12. Sample Notifications & Audit Activity Log
    db.session.add_all([
        Notification(
            user_id=staff_users[0].id,
            proposal_id=proposals[0].id,
            notification_type="EMAIL_DRAFT",
            title="Draft Email Baru Menunggu Verifikasi",
            message=f"Email proposal '{proposals[0].event_name}' perlu diverifikasi sebelum diproses.",
            link_url="/email-integration/",
            is_read=False,
        ),
        Notification(
            user_id=leader_user.id,
            proposal_id=proposals[19].id,
            notification_type="APPROVAL_NEEDED",
            title="Proposal Menunggu Persetujuan Pimpinan",
            message=f"Proposal {proposals[19].registration_number} telah selesai dievaluasi.",
            link_url="/approvals/",
            is_read=False,
        ),
        Notification(
            user_id=finance_user.id,
            proposal_id=proposals[35].id,
            notification_type="PAYMENT_UPDATE",
            title="Dokumen Pembayaran Menunggu Verifikasi Finance",
            message=f"Berkas pembayaran untuk {proposals[35].registration_number} siap diperiksa.",
            link_url="/payments/",
            is_read=False,
        ),
        ActivityLog(
            user_id=admin_user.id,
            module="system",
            action="seed_database",
            entity_type="Database",
            entity_id="initial_demo",
            description="Seeder prototype RUANG MITRA dijalankan (5 user, 20 organisasi, 50 proposal).",
            metadata_json={"users": 5, "organizations": 20, "proposals": 50},
            ip_address="127.0.0.1",
        ),
    ])

    db.session.commit()
    return {
        "skipped": False,
        "users": len(users_by_username),
        "organizations": len(organizations),
        "proposals": len(proposals),
        "payment_entities": len(entities_list),
        "email_messages": len(email_messages),
        "sp_count": sp_counter,
        "dn_count": dn_counter,
        "payments": payment_counter,
    }
