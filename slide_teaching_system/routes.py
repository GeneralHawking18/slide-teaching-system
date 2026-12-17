"""HTTP routes."""
import os
import shutil

from flask import (
    Blueprint, Response, abort, current_app, redirect, render_template, request, session, url_for,
)

from . import auth
from .services.drive import DriveUploader
from .services.slides import SlidesService, presentation_urls
from .services.speech import audio_to_mp4, text_to_mp3

bp = Blueprint("main", __name__)

ALLOWED_SLIDE_EXTENSIONS = (".ppt", ".pptx")


@bp.route("/")
def index():
    return render_template("index.html", name=session.get("name"))


@bp.route("/login")
def login():
    return redirect(auth.authorization_url())


@bp.route("/callback")
def callback():
    auth.handle_callback(request.url)
    return redirect(url_for("main.index"))


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("main.index"))


@bp.route("/upload_slide")
@auth.login_required
def upload_slide():
    return render_template("upload_slide.html")


@bp.route("/upload", methods=["POST"])
@auth.login_required
def upload():
    file = request.files.get("file")
    if not file or not file.filename.lower().endswith(ALLOWED_SLIDE_EXTENSIONS):
        abort(400, "Please upload a .ppt or .pptx file")
    uploaded = DriveUploader(auth.current_credentials()).upload_presentation(file)
    url, slide_url = presentation_urls(uploaded["id"])
    return render_template("play_slides.html", url=url, slide_url=slide_url)


@bp.route("/play_slides/<presentation_id>")
@auth.login_required
def play_slides(presentation_id):
    url, slide_url = presentation_urls(presentation_id)
    return render_template("play_slides.html", url=url, slide_url=slide_url)


@bp.route("/speak/<presentation_id>/<int:slide_number>")
@auth.login_required
def speak(presentation_id, slide_number):
    """Read a slide's speaker notes aloud (slide ids follow the 'p<number>' convention)."""
    note = SlidesService(auth.current_credentials()).get_speaker_note(
        presentation_id, f"p{slide_number}"
    )
    if note is None:
        abort(404, "Slide not found")
    if not note.strip():
        abort(404, "This slide has no speaker notes")
    lang = current_app.config["SETTINGS"].tts_lang
    return Response(text_to_mp3(note, lang), mimetype="audio/mpeg")


@bp.route("/read_content")
def read_content():
    return render_template("tts.html")


@bp.route("/read", methods=["POST"])
def read():
    text = request.form.get("text", "").strip()
    if not text:
        abort(400, "Text is required")
    lang = request.form.get("lang") or current_app.config["SETTINGS"].tts_lang
    return Response(text_to_mp3(text, lang), mimetype="audio/mpeg")


@bp.route("/record-audio")
@auth.login_required
def record_audio():
    return render_template("rec_audio.html")


@bp.route("/save-record", methods=["POST"])
@auth.login_required
def save_record():
    """Store a browser recording on Drive as an mp4, optionally embedding it into a slide."""
    file = request.files.get("file")
    if not file:
        abort(400, "No audio file in request")
    mp4_path = audio_to_mp4(file)
    try:
        audio_id = DriveUploader(auth.current_credentials()).upload_video(mp4_path)
    finally:
        shutil.rmtree(os.path.dirname(mp4_path), ignore_errors=True)

    presentation_id = request.form.get("presentation_id")
    slide_number = request.form.get("slide_number")
    if presentation_id and slide_number:
        SlidesService(auth.current_credentials()).insert_drive_video(
            presentation_id, f"p{slide_number}", audio_id
        )
    return {"drive_file_id": audio_id}


@bp.route("/import_audio/<audio_id>/<presentation_id>/<int:slide_number>")
@auth.login_required
def import_audio(audio_id, presentation_id, slide_number):
    SlidesService(auth.current_credentials()).insert_drive_video(
        presentation_id, f"p{slide_number}", audio_id
    )
    return Response("Audio inserted successfully", status=200)
