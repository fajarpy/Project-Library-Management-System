import pytest
from app import create_app
from app.extensions import db
from app.models import Book, Journal, RegularMember, PremiumMember


@pytest.fixture
def app():
    app = create_app()
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["TESTING"] = True
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


def test_book_borrow_duration(app):
    book = Book(title="Test Book", author="Test Author")
    assert book.get_borrow_duration() == 14
    assert book.get_late_fee_per_day() == 1000


def test_journal_polymorphism_different_from_book(app):
    """Test bahwa polymorphism benar-benar menghasilkan nilai berbeda."""
    book = Book(title="B", author="A")
    journal = Journal(title="J", author="A")
    assert book.get_borrow_duration() != journal.get_borrow_duration()


def test_member_password_is_hashed(app):
    member = RegularMember(full_name="Test", email="test@mail.com")
    member.password = "secret123"
    assert member.check_password("secret123") is True
    assert member.check_password("wrongpass") is False


def test_premium_member_has_higher_limit_than_regular(app):
    regular = RegularMember(full_name="R", email="r@mail.com")
    premium = PremiumMember(full_name="P", email="p@mail.com")
    assert premium.get_max_borrow_limit() > regular.get_max_borrow_limit()
