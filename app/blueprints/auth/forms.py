"""WTForms definitions for Authentication module."""

from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Length


class LoginForm(FlaskForm):
    """CSRF-protected login form with Indonesian validation messages."""

    username = StringField(
        "Nama Pengguna atau Email",
        validators=[
            DataRequired(message="Nama pengguna atau email wajib diisi."),
            Length(min=3, max=150, message="Panjang input minimal 3 karakter."),
        ],
    )
    password = PasswordField(
        "Kata Sandi",
        validators=[
            DataRequired(message="Kata sandi wajib diisi."),
        ],
    )
    remember_me = BooleanField("Ingat sesi saya")
    submit = SubmitField("Masuk ke Sistem")
