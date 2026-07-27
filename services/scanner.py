from pathlib import Path

from flask import current_app

from extensions import db
from models import Document, Video


def sync_local_files() -> None:
    document_dir = Path(current_app.config["DOCUMENT_FOLDER"])
    video_dir = Path(current_app.config["VIDEO_FOLDER"])

    for path in document_dir.iterdir():
        if path.is_file() and not Document.query.filter_by(filename=path.name).first():
            db.session.add(Document(
                title=path.stem.replace("_", " ").title(),
                filename=path.name,
                file_type=path.suffix.lower().lstrip("."),
                size_bytes=path.stat().st_size,
                category="Tự động quét",
            ))

    for path in video_dir.iterdir():
        if path.is_file() and path.suffix.lower() == ".mp4":
            if not Video.query.filter_by(source=path.name).first():
                db.session.add(Video(
                    title=path.stem.replace("_", " ").title(),
                    source=path.name,
                    source_type="local",
                    category="Tự động quét",
                ))
    db.session.commit()
