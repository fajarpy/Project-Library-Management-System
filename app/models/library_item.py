from app.extensions import db


class LibraryItem(db.Model):
    __tablename__ = "library_items"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))
    stock = db.Column(db.Integer, default=1)

    # single table inheritance / joined table inheritance (pilih salah satu nanti)
    item_type = db.Column(db.String(20))  # 'book' | 'journal' | 'thesis'

    __mapper_args__ = {
        "polymorphic_identity": "library_item",
        "polymorphic_on": item_type,
    }

    # ---------- ENCAPSULATION (contoh getter/setter manual, opsional) ----------
    def get_title(self):
        return self.title

    def set_title(self, new_title: str):
        if not new_title or len(new_title.strip()) == 0:
            raise ValueError("Judul tidak boleh kosong")
        self.title = new_title.strip()

    # ---------- METHOD YANG WAJIB DI-OVERRIDE (POLYMORPHISM) ----------
    def get_borrow_duration(self) -> int:
        """Lama hari peminjaman default. HARUS di-override oleh subclass."""
        raise NotImplementedError("Subclass harus implement get_borrow_duration()")

    def get_late_fee_per_day(self) -> int:
        """Denda per hari telat. HARUS di-override oleh subclass."""
        raise NotImplementedError("Subclass harus implement get_late_fee_per_day()")

    def __repr__(self):
        return f"<LibraryItem {self.item_type} - {self.title}>"
