"""Read speaker notes from Google Slides and embed audio into slides."""
from googleapiclient.discovery import build

# Size and position of the embedded audio, in EMU (1 cm = 360000 EMU).
AUDIO_SIZE = {
    "width": {"magnitude": 3000000, "unit": "EMU"},
    "height": {"magnitude": 3000000, "unit": "EMU"},
}
AUDIO_TRANSFORM = {
    "scaleX": 1,
    "scaleY": 1,
    "translateX": 311708,
    "translateY": 744575,
    "unit": "EMU",
}


def presentation_urls(presentation_id: str, first_slide_id: str = "p1") -> tuple[str, str]:
    url = f"https://docs.google.com/presentation/d/{presentation_id}/edit"
    return url, f"{url}#slide=id.{first_slide_id}"


class SlidesService:
    def __init__(self, credentials):
        self.service = build("slides", "v1", credentials=credentials)

    def get_speaker_note(self, presentation_id: str, slide_id: str) -> str | None:
        """Return the speaker notes of a slide, '' if it has none, None if the slide is missing."""
        presentation = self.service.presentations().get(presentationId=presentation_id).execute()
        slide = next(
            (s for s in presentation.get("slides", []) if s.get("objectId") == slide_id), None
        )
        if slide is None:
            return None

        notes_page = slide.get("slideProperties", {}).get("notesPage", {})
        shape_id = notes_page.get("notesProperties", {}).get("speakerNotesObjectId")
        shape = next(
            (e for e in notes_page.get("pageElements", []) if e.get("objectId") == shape_id), None
        )
        if shape is None:
            return ""
        return "".join(
            el.get("textRun", {}).get("content", "")
            for el in shape.get("shape", {}).get("text", {}).get("textElements", [])
        )

    def insert_drive_video(self, presentation_id: str, slide_id: str, drive_file_id: str) -> dict:
        request = {
            "createVideo": {
                "source": "DRIVE",
                "id": drive_file_id,
                "elementProperties": {
                    "pageObjectId": slide_id,
                    "size": AUDIO_SIZE,
                    "transform": AUDIO_TRANSFORM,
                },
            }
        }
        return (
            self.service.presentations()
            .batchUpdate(presentationId=presentation_id, body={"requests": [request]})
            .execute()
        )
