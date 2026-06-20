from app.extensions import db
from app.models.library_item import LibraryItem


class Thesis(LibraryItem):
    __tablename__ = "theses"

    id = db.Column(db.Integer, db.ForeignKey("library_items.id"), primary_key=True)
    university = db.Column(db.String(150))
    year = db.Column(db.Integer)

    __mapper_args__ = {
        "polymorphic_identity": "thesis",
    }

    def get_borrow_duration(self) -> int:
        return 2  # referensi, hanya boleh dipinjam sebentar

    def get_late_fee_per_day(self) -> int:
        return 3000  # denda paling mahal karena koleksi terbatas
