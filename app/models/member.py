from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db


class Member(UserMixin, db.Model):
    __tablename__ = "members"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    
    # --- PERBAIKAN 1: Gunakan single underscore (_) ---
    _password_hash = db.Column("password_hash", db.String(255), nullable=False)
    
    role = db.Column(db.String(20), default="member")
    member_type = db.Column(db.String(20)) 

    __mapper_args__ = {
        "polymorphic_identity": "member",
        "polymorphic_on": member_type,
    }

    @property
    def password(self):
        raise AttributeError("Password tidak bisa dibaca langsung")

    @password.setter
    def password(self, plain_password: str):
        self._password_hash = generate_password_hash(plain_password)

    def check_password(self, plain_password: str) -> bool:
        return check_password_hash(self._password_hash, plain_password)

    def get_max_borrow_limit(self) -> int:
        raise NotImplementedError("Subclass harus implement get_max_borrow_limit()")

    def get_borrow_extension_days(self) -> int:
        raise NotImplementedError("Subclass harus implement get_borrow_extension_days()")

    def __repr__(self):
        return f"<Member {self.member_type} - {self.full_name}>"