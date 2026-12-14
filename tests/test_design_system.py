"""Tests for Design System, Layout, Sidebar Role Visibility, Status Badges, and Showcase."""

from __future__ import annotations

from app.constants import (
    PROPOSAL_STATUS_STYLES,
    ROLE_ADMINISTRATOR,
    ROLE_FINANCE,
    ROLE_PIMPINAN,
    ROLE_STAFF_CORPORATE_STRATEGY,
    VALID_PROPOSAL_STATUSES,
    get_sidebar_menu_for_role,
)


def test_design_system_showcase_renders_all_components(client):
    resp = client.get("/design-system/")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)

    # Verify design tokens, typography, and component sections
    assert "#10283D" in html
    assert "#00776A" in html
    assert "Plus Jakarta Sans" in html
    assert "Design System &amp; Komponen UI" in html
    assert "Searchable Dropdown" in html
    assert "Drag &amp; Drop" in html
    assert "Area Pratinjau Dokumen" in html
    assert "RuangMitraUI.confirm" in html
    assert "RuangMitraUI.toast" in html


def test_dashboard_and_new_navigation_routes_respond(client):
    for path in ("/dashboard/", "/proposals/create", "/proposals/create?channel=email", "/settings/master-data"):
        resp = client.get(path)
        assert resp.status_code == 200
        html = resp.get_data(as_text=True)
        assert "RUANG MITRA" in html
        assert 'id="rm-global-search-input"' in html


def test_all_14_status_badges_have_labels_and_colors():
    assert set(PROPOSAL_STATUS_STYLES.keys()) == VALID_PROPOSAL_STATUSES
    for code, style in PROPOSAL_STATUS_STYLES.items():
        assert style["label"], f"Status {code} missing Indonesian label"
        assert style["badge_class"], f"Status {code} missing badge class"
        assert style["dot_class"], f"Status {code} missing dot class"


def test_sidebar_menu_filtered_by_user_role():
    admin_groups = {g["id"]: [i["key"] for i in g["items"]] for g in get_sidebar_menu_for_role(ROLE_ADMINISTRATOR)}
    assert "pengaturan" in admin_groups
    assert "users" in admin_groups["pengaturan"]
    assert "settings" in admin_groups["pengaturan"]

    finance_groups = {g["id"]: [i["key"] for i in g["items"]] for g in get_sidebar_menu_for_role(ROLE_FINANCE)}
    assert "pengaturan" not in finance_groups
    assert "payments" in finance_groups["administrasi"]
    assert "proposals_create" not in finance_groups["manajemen_proposal"]

    leader_groups = {g["id"]: [i["key"] for i in g["items"]] for g in get_sidebar_menu_for_role(ROLE_PIMPINAN)}
    assert "approvals" in leader_groups["manajemen_proposal"]
    assert "pengaturan" not in leader_groups

    staff_groups = {g["id"]: [i["key"] for i in g["items"]] for g in get_sidebar_menu_for_role(ROLE_STAFF_CORPORATE_STRATEGY)}
    assert "proposals_create" in staff_groups["manajemen_proposal"]
    assert "letters" in staff_groups["administrasi"]
    assert "pengaturan" not in staff_groups
