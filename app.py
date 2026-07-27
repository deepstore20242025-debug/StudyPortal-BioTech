import logging
from pathlib import Path

from flask import Flask, render_template

from config import Config
from extensions import csrf, db, login_manager


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    Path(app.config["DOCUMENT_FOLDER"]).mkdir(parents=True, exist_ok=True)
    Path(app.config["VIDEO_FOLDER"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Vui lòng đăng nhập để tiếp tục."

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    from models import User
    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.admin import admin_bp
    from routes.api import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    @login_manager.user_loader
    def load_user(user_id: str):
        return db.session.get(User, int(user_id))

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404, message="Không tìm thấy trang."), 404

    @app.errorhandler(413)
    def too_large(_error):
        return render_template("error.html", code=413, message="Tệp vượt quá 32 MB."), 413

    @app.errorhandler(500)
    def server_error(error):
        app.logger.exception(error)
        return render_template("error.html", code=500, message="Đã xảy ra lỗi hệ thống."), 500

    with app.app_context():
        db.create_all()
        from services.seed import seed_database
        from services.scanner import sync_local_files
        seed_database()
        sync_local_files()

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000, debug=True)
