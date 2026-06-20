import re
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db
from app.models import RegularMember, PremiumMember, Member

auth_bp = Blueprint("auth", __name__)

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        confirm_password = request.form.get("confirm_password") or ""
        member_type = request.form.get("member_type", "regular")

        errors = []

        # ---------- form validation ----------
        if not full_name or len(full_name) < 3:
            errors.append("Nama lengkap minimal 3 karakter.")
        if not email or not EMAIL_REGEX.match(email):
            errors.append("Format email tidak valid.")
        if not password or len(password) < 6:
            errors.append("Password minimal 6 karakter.")
        if password != confirm_password:
            errors.append("Konfirmasi password tidak cocok.")
        if member_type not in ("regular", "premium"):
            errors.append("Tipe member tidak valid.")
        if email and Member.query.filter_by(email=email).first():
            errors.append("Email sudah terdaftar, gunakan email lain.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "auth/register.html",
                full_name=full_name,
                email=email,
                member_type=member_type,
            )

        try:
            # contoh polymorphism: pilih class sesuai tipe member yang dipilih user
            if member_type == "premium":
                new_member = PremiumMember(full_name=full_name, email=email)
            else:
                new_member = RegularMember(full_name=full_name, email=email)

            new_member.password = password  # pakai setter (encapsulation)
            db.session.add(new_member)
            db.session.commit()
        except Exception:
            db.session.rollback()
            flash("Terjadi kesalahan saat menyimpan data. Silakan coba lagi.", "danger")
            return render_template(
                "auth/register.html",
                full_name=full_name,
                email=email,
                member_type=member_type,
            )

        flash("Registrasi berhasil, silakan login.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        if not email or not password:
            flash("Email dan password wajib diisi.", "danger")
            return render_template("auth/login.html", email=email)

        member = Member.query.filter_by(email=email).first()
        if member and member.check_password(password):
            login_user(member)
            flash(f"Selamat datang, {member.full_name}!", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("dashboard.index"))

        flash("Email atau password salah.", "danger")
        return render_template("auth/login.html", email=email)

    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Anda telah logout.", "success")
    return redirect(url_for("auth.login"))
