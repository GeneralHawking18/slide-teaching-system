# Slide Teaching System

A small Flask web app that turns a PowerPoint deck into a narrated lesson using Google Slides:

- **Upload** a `.ppt`/`.pptx` → it is converted to Google Slides in your Drive and played in the browser.
- **Speak** — read the current slide's speaker notes aloud with text-to-speech (gTTS).
- **Record** narration in the browser → stored on Drive as an mp4 and embedded into a slide
  (Google Slides can only embed Drive videos, so the audio is wrapped with a still cover image).
- **Text to speech** playground for arbitrary text.

Users sign in with Google OAuth 2.0; every request runs with the signed-in user's own credentials.

## Project structure

```
slide_teaching_system/
├── __init__.py        # create_app() factory
├── config.py          # Settings loaded from .env
├── auth.py            # Google OAuth login, per-user credentials in the session
├── routes.py          # HTTP routes (Flask blueprint)
├── services/
│   ├── drive.py       # upload presentations / recordings to Google Drive
│   ├── slides.py      # read speaker notes, embed videos (Google Slides API)
│   └── speech.py      # gTTS + audio → mp4 conversion (moviepy)
├── templates/         # HTML pages
└── static/cover.jpg   # cover image for recorded narration
run.py                 # development server
```

## Setup

Requirements: Python ≥ 3.10 and `ffmpeg` on your PATH (used by moviepy).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill it in
```

### Google Cloud

1. Create a project and enable the **Google Slides API** and **Google Drive API**.
2. Configure the OAuth consent screen and add yourself as a test user.
3. Create an **OAuth client ID → Web application** with redirect URI
   `https://127.0.0.1:5000/callback`.
4. Put the client ID and secret into `.env` (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`).

## Run

```bash
python run.py
```

Open <https://127.0.0.1:5000> (accept the self-signed certificate warning), log in with Google, then upload a deck.

| Route | Purpose |
|---|---|
| `/upload_slide` | upload a deck and play it |
| `/play_slides/<presentation_id>` | play an existing Google Slides deck |
| `/speak/<presentation_id>/<n>` | speaker notes of slide `p<n>` as mp3 |
| `/record-audio` | record narration in the browser |
| `/read_content` | text-to-speech playground |

## Notes

- Slide ids are assumed to follow the `p1, p2, …` pattern that Google uses when converting PowerPoint files.
- Built in 2023 as a university project at Hanoi University of Science and Technology.
