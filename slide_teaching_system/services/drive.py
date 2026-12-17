"""Upload files to Google Drive."""
from datetime import datetime
from io import BytesIO

from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload


class DriveUploader:
    def __init__(self, credentials):
        self.service = build("drive", "v3", credentials=credentials)

    def upload_presentation(self, file) -> dict:
        """Upload a .ppt/.pptx from a Flask request; Drive converts it to Google Slides."""
        created_at = datetime.now().strftime("%Y%m%d%H%M%S")
        metadata = {
            "name": f"{file.filename} ({created_at})",
            "mimeType": "application/vnd.google-apps.presentation",
        }
        media = MediaIoBaseUpload(file.stream, file.mimetype, resumable=True)
        return (
            self.service.files()
            .create(body=metadata, media_body=media, fields="id, name, mimeType, webViewLink")
            .execute()
        )

    def upload_video(self, path: str, name: str = "recording.mp4") -> str:
        """Upload an mp4 and return its Drive file id."""
        with open(path, "rb") as fh:
            media = MediaIoBaseUpload(BytesIO(fh.read()), "video/mp4", resumable=True)
        response = (
            self.service.files()
            .create(body={"name": name, "mimeType": "video/mp4"}, media_body=media, fields="id")
            .execute()
        )
        return response["id"]
