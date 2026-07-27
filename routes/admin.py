import shutil
from datetime import datetime
from pathlib import Path

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import login_required

from extensions import db
from models import Chemical, Document, Equipment, Quiz, User, Video
from utils.decorators import admin_required
from utils.security import save_upload

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@login_required
@admin_required
def dashboard():
    stats = {
        "users": User.query.count(), "documents": Document.query.count(),
        "videos": Video.query.count(), "quizzes": Quiz.query.count(),
        "chemicals": Chemical.query.count(), "equipments": Equipment.query.count(),
    }
    return render_template("admin.html", stats=stats,
                           documents=Document.query.order_by(Document.updated_at.desc()).limit(8).all(),
                           users=User.query.order_by(User.created_at.desc()).limit(8).all())


@admin_bp.post("/upload-document")
@login_required
@admin_required
def upload_document():
    file = request.files.get("file")
    try:
        uploaded_name = save_upload(file)
        upload_path = Path(current_app.config["UPLOAD_FOLDER"]) / uploaded_name
        original = Path(file.filename).name
        target = Path(current_app.config["DOCUMENT_FOLDER"]) / original
        shutil.move(upload_path, target)
        doc = Document(title=request.form.get("title") or target.stem,
                       filename=target.name, category=request.form.get("category") or "Tổng hợp",
                       file_type=target.suffix.lstrip(".").lower(), size_bytes=target.stat().st_size)
        db.session.add(doc)
        db.session.commit()
        flash("Đã tải tài liệu lên.", "success")
    except Exception as exc:
        current_app.logger.exception(exc)
        flash(str(exc), "danger")
    return redirect(url_for("admin.dashboard"))


@admin_bp.post("/backup")
@login_required
@admin_required
def backup():
    source = Path(current_app.root_path) / "database.db"
    backup_dir = Path(current_app.root_path) / "database" / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    target = backup_dir / f"database_{datetime.now():%Y%m%d_%H%M%S}.db"
    shutil.copy2(source, target)
    flash(f"Đã sao lưu: {target.name}", "success")
    return redirect(url_for("admin.dashboard"))
