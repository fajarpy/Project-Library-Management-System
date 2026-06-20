from datetime import datetime, timedelta
from app.extensions import db


class BorrowRecord(db.Model):
    __tablename__ = "borrow_records"

    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey("members.id"), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey("library_items.id"), nullable=False)

    borrow_date = db.Column(db.DateTime, default=datetime.utcnow)
    due_date = db.Column(db.DateTime, nullable=False)
    return_date = db.Column(db.DateTime, nullable=True)

    status = db.Column(db.String(20), default="borrowed")  # borrowed | returned | overdue
    fine_amount = db.Column(db.Integer, default=0)

    member = db.relationship("Member", backref="borrow_records")
    item = db.relationship("LibraryItem", backref="borrow_records")

    # ---------- BUSINESS LOGIC: dipanggil dari controller ----------
    def calculate_fine(self) -> int:
        """
        Hitung denda otomatis berdasarkan polymorphic get_late_fee_per_day()
        milik item yang dipinjam. Ini contoh polymorphism dipakai di logic nyata.
        """
        today = datetime.utcnow()
        if today <= self.due_date:
            return 0
        days_late = (today - self.due_date).days
        return days_late * self.item.get_late_fee_per_day()

    def is_overdue(self) -> bool:
        return self.return_date is None and datetime.utcnow() > self.due_date

    def __repr__(self):
        return f"<BorrowRecord member={self.member_id} item={self.item_id} status={self.status}>"
