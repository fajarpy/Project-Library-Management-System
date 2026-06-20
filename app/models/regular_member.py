from app.models.member import Member


class RegularMember(Member):
    __mapper_args__ = {
        "polymorphic_identity": "regular",
    }

    def get_max_borrow_limit(self) -> int:
        return 2  # member biasa max pinjam 2 item sekaligus

    def get_borrow_extension_days(self) -> int:
        return 0  # tidak boleh perpanjang
