import json
from pathlib import Path

from flask import Blueprint, abort, current_app, redirect, render_template, request, send_from_directory, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_

from extensions import db
from models import Chemical, Document, Download, Equipment, History, Quiz, Video

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    stats = {"documents": Document.query.count(), "videos": Video.query.count(), "quizzes": Quiz.query.count()}
    return render_template("index.html", stats=stats, latest_docs=Document.query.order_by(Document.updated_at.desc()).limit(4).all())
@main_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")
@main_bp.route("/handbook")
def handbook():
    query = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    docs = Document.query.filter_by(file_type="pdf")
    if query:
        docs = docs.filter(Document.title.ilike(f"%{query}%"))
    if category:
        docs = docs.filter_by(category=category)
    categories = [r[0] for r in db.session.query(Document.category).distinct()]
    return render_template("handbook.html", documents=docs.order_by(Document.updated_at.desc()).all(), categories=categories)


@main_bp.route("/reader/<int:document_id>")
def reader(document_id):
    document = db.get_or_404(Document, document_id)
    if document.file_type != "pdf":
        abort(400)
    return render_template("reader.html", document=document)


@main_bp.route("/documents/<path:filename>")
def serve_document(filename):
    return send_from_directory(current_app.config["DOCUMENT_FOLDER"], filename)


@main_bp.route("/downloads")
def downloads():
    query = request.args.get("q", "").strip()
    docs = Document.query
    if query:
        docs = docs.filter(or_(Document.title.ilike(f"%{query}%"), Document.category.ilike(f"%{query}%")))
    return render_template("downloads.html", documents=docs.order_by(Document.updated_at.desc()).all())


@main_bp.route("/download/<int:document_id>")
def download_document(document_id):
    document = db.get_or_404(Document, document_id)
    document.download_count += 1
    db.session.add(Download(user_id=current_user.id if current_user.is_authenticated else None,
                            document_id=document.id, ip_address=request.remote_addr or ""))
    db.session.commit()
    return send_from_directory(current_app.config["DOCUMENT_FOLDER"], document.filename, as_attachment=True)


@main_bp.route("/videos")
def videos():
    query = request.args.get("q", "").strip()
    items = Video.query
    if query:
        items = items.filter(Video.title.ilike(f"%{query}%"))
    return render_template("videos.html", videos=items.order_by(Video.updated_at.desc()).all())


@main_bp.route("/videos/files/<path:filename>")
def serve_video(filename):
    return send_from_directory(current_app.config["VIDEO_FOLDER"], filename)


@main_bp.route("/chatbot")
def chatbot():
    return render_template("chatbot.html")


@main_bp.route("/quizzes")
def quizzes():
    return render_template("quiz.html", quizzes=Quiz.query.filter_by(published=True).all())


@main_bp.route("/quiz/<int:quiz_id>", methods=["GET", "POST"])
def take_quiz(quiz_id):
    quiz = db.get_or_404(Quiz, quiz_id)
    result = None
    if request.method == "POST":
        total = sum(q.points for q in quiz.questions) or 1
        earned = 0
        review = []
        for question in quiz.questions:
            selected = request.form.get(f"question_{question.id}")
            correct = next((a for a in question.answers if a.is_correct), None)
            is_correct = bool(correct and selected and int(selected) == correct.id)
            if is_correct:
                earned += question.points
            review.append({"question": question.prompt, "selected": selected, "correct": correct.content if correct else "", "is_correct": is_correct, "explanation": question.explanation})
        score = round(earned / total * 10, 2)
        db.session.add(History(user_id=current_user.id if current_user.is_authenticated else None,
                               item_type="quiz", item_id=quiz.id, score=score, details=json.dumps(review, ensure_ascii=False)))
        db.session.commit()
        result = {"score": score, "review": review}
    return render_template("take_quiz.html", quiz=quiz, result=result)


@main_bp.route("/chemicals")
def chemicals():
    query = request.args.get("q", "").strip()
    items = Chemical.query
    if query:
        items = items.filter(or_(Chemical.name.ilike(f"%{query}%"), Chemical.formula.ilike(f"%{query}%"), Chemical.cas.ilike(f"%{query}%")))
    return render_template("chemicals.html", chemicals=items.all(), query=query)


@main_bp.route("/equipments")
def equipments():
    query = request.args.get("q", "").strip()
    items = Equipment.query
    if query:
        items = items.filter(Equipment.name.ilike(f"%{query}%"))
    return render_template("equipments.html", equipments=items.all(), query=query)
