from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Member, BorrowRecord, RegularMember, PremiumMember

member_bp = Blueprint("member", __name__)


def admin_required(f):
    """Decorator sederhana untuk role-based access control."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.role != "admin":
            abort(403)
        return f(*args, **kwargs)
    return decorated


@member_bp.route("/")
@login_required
@admin_required
def list_members():
    members = Member.query.order_by(Member.id).all()
    return render_template("members/list.html", members=members)


@member_bp.route("/create", methods=["GET", "POST"])
@login_required
@admin_required
def create_member():
    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        role = request.form.get("role", "member")
        member_type = request.form.get("member_type", "regular")  # 'regular' atau 'premium'

        # Validasi input
        errors = []
        if not full_name or len(full_name) < 3:
            errors.append("Nama lengkap minimal 3 karakter.")
        if not email:
            errors.append("Email wajib diisi.")
        if not password or len(password) < 6:
            errors.append("Password minimal 6 karakter.")
        if role not in ("member", "admin"):
            errors.append("Role tidak valid.")
        if member_type not in ("regular", "premium"):
            errors.append("Tipe member tidak valid.")
        if email and Member.query.filter_by(email=email).first():
            errors.append("Email tersebut sudah terdaftar.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "members/form.html",
                form_data=request.form
            )

        try:
            # Gunakan subclass yang tepat agar polymorphism bekerja dengan benar
            # (RegularMember/PremiumMember punya implementasi get_max_borrow_limit(), dll.)
            if member_type == "premium":
                new_member = PremiumMember(full_name=full_name, email=email, role=role)
            else:
                new_member = RegularMember(full_name=full_name, email=email, role=role)

            # Property setter password akan otomatis menghash password ini (encapsulation)
            new_member.password = password

            db.session.add(new_member)
            db.session.commit()

            flash("Member baru berhasil ditambahkan.", "success")
            return redirect(url_for("member.list_members"))

        except Exception:
            db.session.rollback()
            flash("Terjadi kesalahan saat menyimpan member ke database.", "danger")
            return render_template("members/form.html", form_data=request.form)

    # GET: tampilkan form kosong
    return render_template("members/form.html")


@member_bp.route("/<int:member_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_member(member_id):
    member = Member.query.get_or_404(member_id)

    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        role = request.form.get("role", member.role)

        if not full_name:
            flash("Nama lengkap wajib diisi.", "danger")
            return render_template("members/form.html", member=member)
        if role not in ("member", "admin"):
            flash("Role tidak valid.", "danger")
            return render_template("members/form.html", member=member)

        try:
            member.full_name = full_name
            member.role = role
            db.session.commit()
        except Exception:
            db.session.rollback()
            flash("Terjadi kesalahan saat mengupdate member.", "danger")
            return render_template("members/form.html", member=member)

        flash("Data member berhasil diupdate.", "success")
        return redirect(url_for("member.list_members"))

    return render_template("members/form.html", member=member)


@member_bp.route("/<int:member_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_member(member_id):
    member = Member.query.get_or_404(member_id)

    if member.id == current_user.id:
        flash("Anda tidak bisa menghapus akun Anda sendiri.", "danger")
        return redirect(url_for("member.list_members"))

    active_loans = BorrowRecord.query.filter_by(member_id=member.id, status="borrowed").count()
    if active_loans > 0:
        flash("Member tidak bisa dihapus karena masih memiliki peminjaman aktif.", "danger")
        return redirect(url_for("member.list_members"))

    try:
        db.session.delete(member)
        db.session.commit()
        flash("Member berhasil dihapus.", "success")
    except Exception:
        db.session.rollback()
        flash("Terjadi kesalahan saat menghapus member.", "danger")

    return redirect(url_for("member.list_members"))