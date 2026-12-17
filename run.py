"""Development entry point: python run.py"""
from slide_teaching_system import create_app

app = create_app()

if __name__ == "__main__":
    settings = app.config["SETTINGS"]
    ssl_context = (
        (settings.ssl_cert_file, settings.ssl_key_file)
        if settings.ssl_cert_file and settings.ssl_key_file
        else "adhoc"  # Google OAuth requires HTTPS; "adhoc" needs the `cryptography` package
    )
    app.run(host="127.0.0.1", port=5000, debug=True, ssl_context=ssl_context)
