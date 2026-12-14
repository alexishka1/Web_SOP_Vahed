"""Authentication routes (Stage 1 foundation shell)."""

from flask import Response, flash, redirect, render_template, url_for
from flask_login import current_user, login_user, logout_user

from app.blueprints.auth import auth_bp
from app.blueprints.auth.forms import LoginForm
from app.services.auth_service import authenticate_user
from app.utils.audit import record_activity


@auth_bp.route("/")
def index() -> Response:
    """Entry route for /auth redirecting to login page."""
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login() -> Response | str:
    """Render and validate login form (full user seeding & guards scheduled in Stage 2)."""
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = LoginForm()
    if form.validate_on_submit():
        user, error_message = authenticate_user(
            username_or_email=form.username.data or "",
            raw_password=form.password.data or "",
        )
        if user is not None:
            login_user(user, remember=bool(form.remember_me.data))
            flash(f"Selamat datang, {user.full_name}.", "success")
            return redirect(url_for("dashboard.index"))
        flash(error_message or "Gagal masuk ke sistem.", "danger")

    return render_template("auth/login.html", form=form, active_module="auth")


@auth_bp.route("/logout", methods=["POST"])
def logout() -> Response:
    """Terminate authenticated user session via CSRF-protected POST."""
    if current_user.is_authenticated:
        record_activity(
            module="auth",
            action="logout",
            user_id=current_user.id,
            entity_type="User",
            entity_id=current_user.id,
            description=f"Pengguna '{current_user.username}' keluar dari sistem.",
            commit=True,
        )
        logout_user()
        flash("Anda telah berhasil keluar dari sistem.", "info")
    return redirect(url_for("auth.login"))
