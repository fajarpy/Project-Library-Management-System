from flask import Flask, render_template
from config import Config
from app.extensions import db, login_manager


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # ---------- init extensions ----------
    db.init_app(app)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        from app.models import Member
        return Member.query.get(int(user_id))

    # ---------- register blueprints (controllers) ----------
    from app.controllers.auth_controller import auth_bp
    from app.controllers.book_controller import book_bp
    from app.controllers.member_controller import member_bp
    from app.controllers.borrow_controller import borrow_bp
    from app.controllers.dashboard_controller import dashboard_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(book_bp, url_prefix="/books")
    app.register_blueprint(member_bp, url_prefix="/members")
    app.register_blueprint(borrow_bp, url_prefix="/borrow")
    app.register_blueprint(dashboard_bp, url_prefix="/")

    # ---------- error handlers ----------
    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    return app
