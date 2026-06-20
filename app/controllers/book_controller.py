from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app.extensions import db
from app.models import Book, Journal, Thesis, LibraryItem

book_bp = Blueprint("book", __name__)

ALLOWED_TYPES = ("book", "journal", "thesis")


@book_bp.route("/")
@login_required
def list_books():
    query = LibraryItem.query
    keyword = (request.args.get("q") or "").strip()
    category = (request.args.get("category") or "").strip()

    if keyword:
        query = query.filter(
            db.or_(
                LibraryItem.title.ilike(f"%{keyword}%"),
                LibraryItem.author.ilike(f"%{keyword}%"),
            )
        )
    if category:
        query = query.filter(LibraryItem.category.ilike(f"%{category}%"))

    items = query.order_by(LibraryItem.id.desc()).all()

    # daftar kategori unik untuk dropdown filter di template
    categories = sorted({i.category for i in LibraryItem.query.all() if i.category})

    return render_template(
        "books/list.html", items=items, categories=categories, keyword=keyword, category=category
    )


@book_bp.route("/create", methods=["GET", "POST"])
@login_required
def create_book():
    if request.method == "POST":
        item_type = request.form.get("item_type", "book")
        title = (request.form.get("title") or "").strip()
        author = (request.form.get("author") or "").strip()
        category = (request.form.get("category") or "").strip()
        stock = request.form.get("stock", "1")

        errors = []
        if not title:
            errors.append("Judul wajib diisi.")
        if not author:
            errors.append("Penulis wajib diisi.")
        if item_type not in ALLOWED_TYPES:
            errors.append("Tipe item tidak valid.")
        try:
            stock = int(stock)
            if stock < 0:
                errors.append("Stok tidak boleh negatif.")
        except (TypeError, ValueError):
            errors.append("Stok harus berupa angka.")
            stock = 1

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("books/form.html", form_data=request.form)

        try:
            extra = {}
            if item_type == "journal":
                extra["issue_number"] = (request.form.get("issue_number") or "").strip()
                year_raw = request.form.get("publish_year")
                extra["publish_year"] = int(year_raw) if year_raw else None
                new_item = Journal(title=title, author=author, category=category, stock=stock, **extra)
            elif item_type == "thesis":
                extra["university"] = (request.form.get("university") or "").strip()
                year_raw = request.form.get("year")
                extra["year"] = int(year_raw) if year_raw else None
                new_item = Thesis(title=title, author=author, category=category, stock=stock, **extra)
            else:
                extra["isbn"] = (request.form.get("isbn") or "").strip()
                extra["publisher"] = (request.form.get("publisher") or "").strip()
                new_item = Book(title=title, author=author, category=category, stock=stock, **extra)

            db.session.add(new_item)
            db.session.commit()
        except Exception:
            db.session.rollback()
            flash("Terjadi kesalahan saat menyimpan item.", "danger")
            return render_template("books/form.html", form_data=request.form)

        flash("Item berhasil ditambahkan.", "success")
        return redirect(url_for("book.list_books"))

    return render_template("books/form.html")


@book_bp.route("/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
def edit_book(item_id):
    item = LibraryItem.query.get_or_404(item_id)

    if request.method == "POST":
        title = (request.form.get("title") or "").strip()
        author = (request.form.get("author") or "").strip()
        category = (request.form.get("category") or "").strip()
        stock = request.form.get("stock", str(item.stock))

        try:
            stock = int(stock)
        except (TypeError, ValueError):
            flash("Stok harus berupa angka.", "danger")
            return render_template("books/form.html", item=item)

        try:
            item.set_title(title)  # pakai setter (encapsulation) -> bisa raise ValueError
        except ValueError as e:
            flash(str(e), "danger")
            return render_template("books/form.html", item=item)

        if not author:
            flash("Penulis wajib diisi.", "danger")
            return render_template("books/form.html", item=item)
        if stock < 0:
            flash("Stok tidak boleh negatif.", "danger")
            return render_template("books/form.html", item=item)

        try:
            item.author = author
            item.category = category
            item.stock = stock
            db.session.commit()
        except Exception:
            db.session.rollback()
            flash("Terjadi kesalahan saat mengupdate item.", "danger")
            return render_template("books/form.html", item=item)

        flash("Item berhasil diupdate.", "success")
        return redirect(url_for("book.list_books"))

    return render_template("books/form.html", item=item)


@book_bp.route("/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_book(item_id):
    item = LibraryItem.query.get_or_404(item_id)
    try:
        db.session.delete(item)
        db.session.commit()
        flash("Item berhasil dihapus.", "success")
    except Exception:
        db.session.rollback()
        flash("Item tidak bisa dihapus karena masih ada riwayat peminjaman terkait.", "danger")

    return redirect(url_for("book.list_books"))


@book_bp.route("/<int:item_id>")
@login_required
def detail_book(item_id):
    item = LibraryItem.query.get_or_404(item_id)
    return render_template("books/detail.html", item=item)
