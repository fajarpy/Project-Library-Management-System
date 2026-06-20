from app.extensions import db
from app.models.library_item import LibraryItem


class Journal(LibraryItem):
    __tablename__ = "journals"

    id = db.Column(db.Integer, db.ForeignKey("library_items.id"), primary_key=True)
    issue_number = db.Column(db.String(20))
    publish_year = db.Column(db.Integer)

    __mapper_args__ = {
        "polymorphic_identity": "journal",
    }

    def get_borrow_duration(self) -> int:
        return 7  # jurnal hanya boleh dipinjam 7 hari

    def get_late_fee_per_day(self) -> int:
        return 2000  # denda lebih mahal dari buku
