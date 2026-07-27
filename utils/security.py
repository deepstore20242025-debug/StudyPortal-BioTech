from pathlib import Path
from uuid import uuid4

from flask import current_app
from werkzeug.utils import secure_filename


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in current_app.config["ALLOWED_EXTENSIONS"]


def save_upload(file_storage) -> str:
    if not file_storage or not file_storage.filename:
        raise ValueError("Không có tệp được chọn.")
    if not allowed_file(file_storage.filename):
        raise ValueError("Định dạng tệp không được hỗ trợ.")
    safe_name = secure_filename(file_storage.filename)
    filename = f"{uuid4().hex}_{safe_name}"
    target = Path(current_app.config["UPLOAD_FOLDER"]) / filename
    file_storage.save(target)
    return filename
