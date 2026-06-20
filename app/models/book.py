from app.extensions import db
from app.models.library_item import LibraryItem


class Book(LibraryItem):
    __tablename__ = "books"

    id = db.Column(db.Integer, db.ForeignKey("library_items.id"), primary_key=True)
    isbn = db.Column(db.String(20))
    publisher = db.Column(db.String(100))

    __mapper_args__ = {
        "polymorphic_identity": "book",
    }

    def get_borrow_duration(self) -> int:
        return 14  # buku boleh dipinjam 14 hari

    def get_late_fee_per_day(self) -> int:
        return 1000  # Rp1.000 / hari telat
