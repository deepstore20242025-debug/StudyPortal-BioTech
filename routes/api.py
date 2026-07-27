from flask import Blueprint, jsonify, request
from flask_login import current_user

from extensions import db
from models import ChatbotLog, History
from services.ai import ask_ai
from utils.security import save_upload

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.post("/chat")
def chat():
    message = (request.form.get("message") or "").strip()
    attachments = []
    for file in request.files.getlist("files"):
        if file and file.filename:
            attachments.append(save_upload(file))
    if not message and not attachments:
        return jsonify({"error": "Vui lòng nhập nội dung."}), 400
    if attachments:
        message += "\n\nTệp đính kèm: " + ", ".join(attachments)
    answer, provider = ask_ai(message)
    db.session.add(ChatbotLog(user_id=current_user.id if current_user.is_authenticated else None,
                              prompt=message, response=answer, provider=provider))
    db.session.commit()
    return jsonify({"answer": answer, "provider": provider})


@api_bp.post("/progress")
def progress():
    data = request.get_json(silent=True) or {}
    item_type = data.get("item_type")
    item_id = int(data.get("item_id", 0))
    progress_value = float(data.get("progress", 0))
    if not item_type or item_id <= 0:
        return jsonify({"error": "Dữ liệu không hợp lệ."}), 400
    history = History.query.filter_by(user_id=current_user.id if current_user.is_authenticated else None,
                                      item_type=item_type, item_id=item_id).order_by(History.updated_at.desc()).first()
    if history:
        history.progress = progress_value
    else:
        db.session.add(History(user_id=current_user.id if current_user.is_authenticated else None,
                               item_type=item_type, item_id=item_id, progress=progress_value))
    db.session.commit()
    return jsonify({"ok": True})
