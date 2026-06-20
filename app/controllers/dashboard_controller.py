from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import LibraryItem, BorrowRecord, Member

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@login_required
def index():
    total_items = LibraryItem.query.count()
    active_borrows = BorrowRecord.query.filter_by(status="borrowed").count()
    overdue = [r for r in BorrowRecord.query.filter_by(status="borrowed").all() if r.is_overdue()]

    stats = {
        "total_items": total_items,
        "active_borrows": active_borrows,
        "overdue_count": len(overdue),
    }

    if current_user.role == "admin":
        stats["total_members"] = Member.query.count()
    else:
        my_active = BorrowRecord.query.filter_by(
            member_id=current_user.id, status="borrowed"
        ).count()
        stats["my_active_borrows"] = my_active
        stats["my_borrow_limit"] = current_user.get_max_borrow_limit()

    return render_template("dashboard.html", stats=stats)
