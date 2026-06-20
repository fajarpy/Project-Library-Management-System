from datetime import datetime, timedelta
from io import BytesIO
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required, current_user
from app.extensions import db
from app.models import BorrowRecord, LibraryItem

borrow_bp = Blueprint("borrow", __name__)


@borrow_bp.route("/")
@login_required
def list_borrows():
    if current_user.role == "admin":
        records = BorrowRecord.query.order_by(BorrowRecord.id.desc()).all()
    else:
        records = (
            BorrowRecord.query.filter_by(member_id=current_user.id)
            .order_by(BorrowRecord.id.desc())
            .all()
        )
    return render_template("borrow/list.html", records=records, now=datetime.utcnow())


@borrow_bp.route("/create", methods=["GET", "POST"])
@login_required
def create_borrow():
    if request.method == "POST":
        item_id = request.form.get("item_id")

        if not item_id:
            flash("Silakan pilih item yang ingin dipinjam.", "danger")
            return redirect(url_for("borrow.create_borrow"))

        item = LibraryItem.query.get_or_404(item_id)

        # ---------- cek apakah member sudah meminjam item yang sama dan belum kembali ----------
        already_borrowed = BorrowRecord.query.filter_by(
            member_id=current_user.id, item_id=item.id, status="borrowed"
        ).first()
        if already_borrowed:
            flash("Anda masih meminjam item ini dan belum mengembalikannya.", "danger")
            return redirect(url_for("borrow.create_borrow"))

        # ---------- cek limit pinjam (polymorphic per member type) ----------
        active_borrows = BorrowRecord.query.filter_by(
            member_id=current_user.id, status="borrowed"
        ).count()

        if active_borrows >= current_user.get_max_borrow_limit():
            flash(
                f"Batas maksimal peminjaman ({current_user.get_max_borrow_limit()} item) "
                f"untuk tipe member Anda sudah tercapai.",
                "danger",
            )
            return redirect(url_for("borrow.list_borrows"))

        if item.stock <= 0:
            flash("Stok item habis, tidak bisa dipinjam.", "danger")
            return redirect(url_for("borrow.create_borrow"))

        try:
            # ---------- due date dihitung dari polymorphic item.get_borrow_duration() ----------
            due_date = datetime.utcnow() + timedelta(days=item.get_borrow_duration())

            record = BorrowRecord(
                member_id=current_user.id,
                item_id=item.id,
                due_date=due_date,
            )
            item.stock -= 1

            db.session.add(record)
            db.session.commit()
        except Exception:
            db.session.rollback()
            flash("Terjadi kesalahan saat mencatat peminjaman.", "danger")
            return redirect(url_for("borrow.create_borrow"))

        flash(
            f"Peminjaman berhasil. Jatuh tempo: {due_date.strftime('%d-%m-%Y')}.", "success"
        )
        return redirect(url_for("borrow.list_borrows"))

    items = LibraryItem.query.filter(LibraryItem.stock > 0).order_by(LibraryItem.title).all()
    return render_template("borrow/form.html", items=items)


@borrow_bp.route("/<int:record_id>/return", methods=["POST"])
@login_required
def return_item(record_id):
    record = BorrowRecord.query.get_or_404(record_id)

    # member biasa hanya boleh mengembalikan miliknya sendiri
    if current_user.role != "admin" and record.member_id != current_user.id:
        flash("Anda tidak memiliki izin untuk mengembalikan item ini.", "danger")
        return redirect(url_for("borrow.list_borrows"))

    if record.status == "returned":
        flash("Item ini sudah dikembalikan sebelumnya.", "danger")
        return redirect(url_for("borrow.list_borrows"))

    try:
        record.return_date = datetime.utcnow()
        record.fine_amount = record.calculate_fine()  # polymorphic fine calculation
        record.status = "returned"
        record.item.stock += 1
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash("Terjadi kesalahan saat mengembalikan item.", "danger")
        return redirect(url_for("borrow.list_borrows"))

    if record.fine_amount > 0:
        flash(f"Item dikembalikan. Denda keterlambatan: Rp{record.fine_amount}", "warning")
    else:
        flash("Item dikembalikan tepat waktu. Tidak ada denda.", "success")

    return redirect(url_for("borrow.list_borrows"))


@borrow_bp.route("/<int:record_id>/download")
@login_required
def download_ebook(record_id):
    """
    Download e-book PDF setelah meminjam.
    Hanya bisa diakses oleh member yang meminjam (atau admin).
    Bisa didownload selama status masih 'borrowed'.
    """
    record = BorrowRecord.query.get_or_404(record_id)

    # Hanya pemilik peminjaman atau admin yang boleh download
    if current_user.role != "admin" and record.member_id != current_user.id:
        flash("Anda tidak memiliki izin untuk mengunduh file ini.", "danger")
        return redirect(url_for("borrow.list_borrows"))

    # Hanya bisa download kalau masih berstatus borrowed (belum dikembalikan)
    if record.status != "borrowed":
        flash("E-book hanya bisa diunduh selama masa peminjaman aktif.", "warning")
        return redirect(url_for("borrow.list_borrows"))

    # Generate PDF sederhana di memory (tanpa perlu file fisik di disk)
    item = record.item
    due_str = record.due_date.strftime("%d %B %Y")
    borrow_str = record.borrow_date.strftime("%d %B %Y")
    member_name = record.member.full_name

    # Konten PDF dalam bentuk teks (menggunakan library bawaan Python)
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
        from reportlab.lib.enums import TA_CENTER, TA_LEFT

        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4,
                                rightMargin=2*cm, leftMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm)

        styles = getSampleStyleSheet()
        story = []

        # Header
        header_style = ParagraphStyle('header', parent=styles['Title'],
                                      fontSize=20, textColor=colors.HexColor('#0369A1'),
                                      spaceAfter=6, alignment=TA_CENTER)
        sub_style = ParagraphStyle('sub', parent=styles['Normal'],
                                   fontSize=11, textColor=colors.HexColor('#475569'),
                                   alignment=TA_CENTER, spaceAfter=4)
        body_style = ParagraphStyle('body', parent=styles['Normal'],
                                    fontSize=11, leading=18, spaceAfter=10)
        label_style = ParagraphStyle('label', parent=styles['Normal'],
                                     fontSize=10, textColor=colors.HexColor('#64748B'))

        story.append(Paragraph("📚 Perpustakaan Digital UBBG", header_style))
        story.append(Paragraph("Universitas Bina Bangsa Getsempena", sub_style))
        story.append(Spacer(1, 0.3*cm))
        story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#0369A1')))
        story.append(Spacer(1, 0.5*cm))

        # Info peminjaman
        type_label = {"book": "Buku", "journal": "Jurnal", "thesis": "Skripsi/Tesis"}.get(item.item_type, "Item")
        data = [
            ["Judul",         item.title],
            ["Penulis",       item.author],
            ["Kategori",      item.category or "-"],
            ["Jenis",         type_label],
            ["Dipinjam oleh", member_name],
            ["Tanggal Pinjam",borrow_str],
            ["Jatuh Tempo",   due_str],
        ]

        table = Table(data, colWidths=[4.5*cm, 12*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#EFF6FF')),
            ('TEXTCOLOR',  (0,0), (0,-1), colors.HexColor('#0369A1')),
            ('FONTNAME',   (0,0), (0,-1), 'Helvetica-Bold'),
            ('FONTSIZE',   (0,0), (-1,-1), 10),
            ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.white, colors.HexColor('#F8FAFC')]),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
            ('PADDING', (0,0), (-1,-1), 8),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(table)
        story.append(Spacer(1, 0.8*cm))

        # Konten e-book
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#CBD5E1')))
        story.append(Spacer(1, 0.4*cm))
        story.append(Paragraph(f"<b>{item.title}</b>", ParagraphStyle(
            'judul_buku', parent=styles['Normal'],
            fontSize=16, textColor=colors.HexColor('#1E3A5F'),
            alignment=TA_CENTER, spaceAfter=4
        )))
        story.append(Paragraph(f"oleh {item.author}", ParagraphStyle(
            'penulis', parent=styles['Normal'],
            fontSize=11, textColor=colors.HexColor('#64748B'),
            alignment=TA_CENTER, spaceAfter=16
        )))

        story.append(Paragraph(
            "Dokumen ini merupakan salinan digital yang diterbitkan oleh Perpustakaan Digital "
            "Universitas Bina Bangsa Getsempena. Konten ini hanya boleh digunakan untuk keperluan "
            "akademik dan pendidikan sesuai dengan masa peminjaman yang telah ditentukan.",
            ParagraphStyle('notice', parent=styles['Normal'],
                           fontSize=9, textColor=colors.HexColor('#94A3B8'),
                           backColor=colors.HexColor('#F1F5F9'),
                           borderPad=8, leading=14, spaceAfter=20)
        ))

        # Isi konten placeholder per tipe
        if item.item_type == "book":
            paragraphs = [
                f"<b>Bab 1 — Pendahuluan</b>",
                f"Buku <i>{item.title}</i> karya {item.author} merupakan referensi penting dalam bidang {item.category}. "
                "Dalam bab pertama ini, pembaca akan diperkenalkan dengan konsep dasar dan latar belakang topik yang dibahas.",
                "<b>Bab 2 — Landasan Teori</b>",
                "Bab ini membahas teori-teori yang menjadi fondasi pembahasan dalam buku ini. "
                "Pemahaman yang kuat terhadap landasan teori sangat diperlukan sebelum melanjutkan ke bab berikutnya.",
                "<b>Bab 3 — Pembahasan Utama</b>",
                "Pembahasan utama buku ini mencakup berbagai aspek yang relevan dengan bidang "
                f"{item.category}. Setiap konsep dijelaskan secara sistematis dan disertai contoh praktis.",
            ]
        elif item.item_type == "journal":
            paragraphs = [
                "<b>Abstrak</b>",
                f"Jurnal ini membahas perkembangan terkini dalam bidang {item.category}. "
                "Penelitian dilakukan dengan metode ilmiah yang terstruktur dan menghasilkan temuan yang signifikan.",
                "<b>1. Pendahuluan</b>",
                "Perkembangan teknologi informasi yang pesat mendorong kebutuhan penelitian yang berkelanjutan. "
                "Jurnal ini menyajikan hasil riset terbaru yang dapat dijadikan referensi akademik.",
                "<b>2. Metodologi</b>",
                "Penelitian ini menggunakan pendekatan kuantitatif dengan pengumpulan data primer melalui survei "
                "dan data sekunder dari berbagai sumber terpercaya.",
            ]
        else:
            paragraphs = [
                "<b>Abstrak</b>",
                f"Penelitian ini berjudul <i>{item.title}</i> dan disusun sebagai karya ilmiah "
                f"pada {item.university}. Penelitian bertujuan untuk mengkaji dan menganalisis "
                f"permasalahan dalam bidang {item.category}.",
                "<b>BAB I — PENDAHULUAN</b>",
                "1.1 Latar Belakang: Perkembangan ilmu pengetahuan dan teknologi mendorong perlunya "
                "penelitian yang mendalam dan sistematis untuk menjawab tantangan yang ada.",
                "1.2 Rumusan Masalah: Berdasarkan latar belakang di atas, penelitian ini merumuskan "
                "beberapa permasalahan utama yang akan dikaji secara komprehensif.",
            ]

        for para in paragraphs:
            story.append(Paragraph(para, body_style))
            story.append(Spacer(1, 0.2*cm))

        # Footer
        story.append(Spacer(1, 1*cm))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#CBD5E1')))
        story.append(Paragraph(
            f"© Perpustakaan Digital UBBG • Diunduh oleh: {member_name} • Berlaku s.d. {due_str}",
            ParagraphStyle('footer', parent=styles['Normal'],
                           fontSize=8, textColor=colors.HexColor('#94A3B8'),
                           alignment=TA_CENTER, spaceBefore=6)
        ))

        doc.build(story)
        buffer.seek(0)

        safe_title = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in item.title)
        filename = f"ebook_{safe_title[:40]}.pdf"

        return send_file(
            buffer,
            as_attachment=True,
            download_name=filename,
            mimetype="application/pdf"
        )

    except ImportError:
        # Fallback: kalau reportlab belum terinstall, kirim TXT
        content = f"""PERPUSTAKAAN DIGITAL UBBG
Universitas Bina Bangsa Getsempena
{'='*50}

INFORMASI PEMINJAMAN
Judul        : {item.title}
Penulis      : {item.author}
Kategori     : {item.category or '-'}
Dipinjam oleh: {member_name}
Tgl Pinjam   : {borrow_str}
Jatuh Tempo  : {due_str}

{'='*50}
{item.title.upper()}
oleh {item.author}

Konten e-book ini tersedia untuk keperluan akademik
selama masa peminjaman aktif.

Harap install reportlab untuk mendapatkan versi PDF:
pip install reportlab

{'='*50}
(c) Perpustakaan Digital UBBG
"""
        buffer = BytesIO(content.encode('utf-8'))
        safe_title = "".join(c if c.isalnum() or c in (' ', '-') else '_' for c in item.title)
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f"ebook_{safe_title[:40]}.txt",
            mimetype="text/plain"
        )