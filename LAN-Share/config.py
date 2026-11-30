import os

class Config:
    SECRET_KEY = os.environ.get("LAN_SHARE_SECRET", "change-this-local-session-secret")
    MAX_CONTENT_LENGTH = int(os.environ.get("LAN_SHARE_MAX_BYTES", str(1024 * 1024 * 1024)))
    PORT = int(os.environ.get("LAN_SHARE_PORT", "5000"))
    # Optional: set LAN_SHARE_PIN environment variable before starting Flask.
    LAN_SHARE_PIN = os.environ.get("LAN_SHARE_PIN", "")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
