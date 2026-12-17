"""Text-to-speech and audio → video conversion."""
import io
import os
import tempfile

from gtts import gTTS
from moviepy.editor import AudioFileClip, ImageClip

COVER_IMAGE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "cover.jpg")


def text_to_mp3(text: str, lang: str = "en") -> bytes:
    buffer = io.BytesIO()
    gTTS(text=text, lang=lang).write_to_fp(buffer)
    return buffer.getvalue()


def audio_to_mp4(uploaded_file, cover_image: str = COVER_IMAGE) -> str:
    """Turn an uploaded audio recording into an mp4 (still cover image + audio).

    Google Slides can only embed Drive *videos*, so recordings are wrapped in a video.
    Returns the path of a temporary mp4; the caller deletes it.
    """
    workdir = tempfile.mkdtemp(prefix="sts-")
    src = os.path.join(workdir, "recording")
    out = os.path.join(workdir, "recording.mp4")
    uploaded_file.save(src)

    audio = AudioFileClip(src)
    try:
        video = ImageClip(cover_image).set_duration(audio.duration).set_audio(audio)
        video.write_videofile(out, codec="libx264", audio_codec="aac", fps=1, logger=None)
    finally:
        audio.close()
        os.remove(src)
    return out
