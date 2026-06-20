from app.models.member import Member


class PremiumMember(Member):
    __mapper_args__ = {
        "polymorphic_identity": "premium",
    }

    def get_max_borrow_limit(self) -> int:
        return 5  # member premium boleh pinjam sampai 5 item

    def get_borrow_extension_days(self) -> int:
        return 7  # boleh perpanjang 7 hari
