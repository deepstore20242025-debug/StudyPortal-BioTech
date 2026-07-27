from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class User(UserMixin, TimestampMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), default="student", nullable=False)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"


class Document(TimestampMixin, db.Model):
    __tablename__ = "documents"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    filename = db.Column(db.String(255), unique=True, nullable=False)
    category = db.Column(db.String(100), default="Tổng hợp")
    description = db.Column(db.Text, default="")
    file_type = db.Column(db.String(20), nullable=False)
    size_bytes = db.Column(db.Integer, default=0)
    download_count = db.Column(db.Integer, default=0)


class Video(TimestampMixin, db.Model):
    __tablename__ = "videos"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    source_type = db.Column(db.String(30), default="local")
    source = db.Column(db.String(500), nullable=False, unique=True)
    category = db.Column(db.String(100), default="Tổng hợp")
    duration = db.Column(db.Integer, default=0)
    thumbnail = db.Column(db.String(500), default="")


class Quiz(TimestampMixin, db.Model):
    __tablename__ = "quizzes"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, default="")
    category = db.Column(db.String(100), default="Sinh học")
    published = db.Column(db.Boolean, default=True)
    questions = db.relationship("Question", backref="quiz", cascade="all, delete-orphan")


class Question(TimestampMixin, db.Model):
    __tablename__ = "questions"
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    prompt = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(30), default="mcq")
    explanation = db.Column(db.Text, default="")
    points = db.Column(db.Float, default=1.0)
    answers = db.relationship("Answer", backref="question", cascade="all, delete-orphan")


class Answer(TimestampMixin, db.Model):
    __tablename__ = "answers"
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_correct = db.Column(db.Boolean, default=False)
    match_key = db.Column(db.String(255), default="")


class Chemical(TimestampMixin, db.Model):
    __tablename__ = "chemicals"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False, index=True)
    formula = db.Column(db.String(100), default="")
    cas = db.Column(db.String(100), default="")
    molecular_weight = db.Column(db.Float, nullable=True)
    structure_url = db.Column(db.String(500), default="")
    properties = db.Column(db.Text, default="")
    safety = db.Column(db.Text, default="")
    storage = db.Column(db.Text, default="")
    applications = db.Column(db.Text, default="")
    image_url = db.Column(db.String(500), default="")


class Equipment(TimestampMixin, db.Model):
    __tablename__ = "equipments"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False, index=True)
    principle = db.Column(db.Text, default="")
    usage = db.Column(db.Text, default="")
    specifications = db.Column(db.Text, default="")
    instructions = db.Column(db.Text, default="")
    safety = db.Column(db.Text, default="")
    image_url = db.Column(db.String(500), default="")
    video_url = db.Column(db.String(500), default="")


class Download(TimestampMixin, db.Model):
    __tablename__ = "downloads"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    document_id = db.Column(db.Integer, db.ForeignKey("documents.id"), nullable=False)
    ip_address = db.Column(db.String(80), default="")


class History(TimestampMixin, db.Model):
    __tablename__ = "history"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    item_type = db.Column(db.String(30), nullable=False)
    item_id = db.Column(db.Integer, nullable=False)
    progress = db.Column(db.Float, default=0)
    score = db.Column(db.Float, nullable=True)
    details = db.Column(db.Text, default="")


class ChatbotLog(TimestampMixin, db.Model):
    __tablename__ = "chatbot_logs"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    prompt = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text, nullable=False)
    provider = db.Column(db.String(50), default="local")
