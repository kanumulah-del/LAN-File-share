from __future__ import annotations

import ipaddress
import os
import secrets
import socket
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import qrcode
from flask import (
    Flask, abort, flash, jsonify, redirect, render_template, request,
    send_file, session, url_for
)
from werkzeug.utils import secure_filename

from config import Config

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
app.config.from_object(Config)
app.config["UPLOAD_FOLDER"] = str(BASE_DIR / "uploads")
app.config["INSTANCE_FOLDER"] = str(BASE_DIR / "instance")
Path(app.config["UPLOAD_FOLDER"]).mkdir(exist_ok=True)
Path(app.config["INSTANCE_FOLDER"]).mkdir(exist_ok=True)

TOKEN_FILE = Path(app.config["INSTANCE_FOLDER"]) / "access_token.txt"
DB_PATH = Path(app.config["INSTANCE_FOLDER"]) / "lan_share.db"


def get_access_token() -> str:
    if TOKEN_FILE.exists():
        token = TOKEN_FILE.read_text(encoding="utf-8").strip()
        if token:
            return token
    token = secrets.token_urlsafe(18)
    TOKEN_FILE.write_text(token, encoding="utf-8")
    return token


ACCESS_TOKEN = get_access_token()


def get_lan_ip() -> str:
    """Best-effort LAN IP discovery; does not send application data."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("192.0.2.1", 80))
        ip = sock.getsockname()[0]
        return ip if ip and not ip.startswith("127.") else "127.0.0.1"
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS transfers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                size INTEGER NOT NULL,
                direction TEXT NOT NULL,
                device_ip TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        db.commit()


def record_transfer(filename: str, size: int, direction: str) -> None:
    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            "INSERT INTO transfers(filename,size,direction,device_ip,created_at) VALUES(?,?,?,?,?)",
            (filename, size, direction, request.remote_addr or "unknown",
             datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"))
        )
        db.commit()


def is_private_client() -> bool:
    """Permit loopback and RFC1918/private LAN clients only."""
    try:
        address = ipaddress.ip_address(request.remote_addr or "")
        return address.is_loopback or address.is_private or address.is_link_local
    except ValueError:
        return False


@app.before_request
def network_and_token_guard():
    # Health endpoint is still restricted to local clients.
    if not is_private_client():
        abort(403)
    if request.endpoint in {"static", "health", "unlock", "login"}:
        return
    if request.view_args and request.view_args.get("token") != ACCESS_TOKEN:
        abort(404)
    if request.endpoint and request.endpoint not in {"index", "health"}:
        if app.config.get("LAN_SHARE_PIN") and not session.get("authenticated"):
            return redirect(url_for("unlock", token=ACCESS_TOKEN))


@app.errorhandler(413)
def too_large(_error):
    if request.path.endswith("/api/upload"):
        return jsonify(error="File is larger than the configured upload limit."), 413
    return "Upload too large. Check the configured file-size limit.", 413


@app.errorhandler(403)
def forbidden(_error):
    return "Access is restricted to private/local network addresses.", 403


@app.errorhandler(404)
def not_found(_error):
    return "Page or file not found.", 404


@app.route("/health")
def health():
    return jsonify(status="ok", app="LAN Share")


@app.route("/")
def index():
    return redirect(url_for("dashboard", token=ACCESS_TOKEN))


@app.route("/s/<token>")
def dashboard(token):
    files = list_shared_files()
    return render_template(
        "dashboard.html",
        files=files,
        host_ip=get_lan_ip(),
        access_url=f"http://{get_lan_ip()}:{app.config['PORT']}/s/{ACCESS_TOKEN}",
        pin_enabled=bool(app.config.get("LAN_SHARE_PIN"))
    )


@app.route("/s/<token>/unlock", methods=["GET", "POST"])
def unlock(token):
    if not app.config.get("LAN_SHARE_PIN"):
        return redirect(url_for("dashboard", token=ACCESS_TOKEN))
    error = None
    if request.method == "POST":
        supplied = request.form.get("pin", "")
        expected = str(app.config["LAN_SHARE_PIN"])
        if secrets.compare_digest(supplied, expected):
            session["authenticated"] = True
            return redirect(url_for("dashboard", token=ACCESS_TOKEN))
        error = "Incorrect PIN. Try again."
    return render_template("unlock.html", token=ACCESS_TOKEN, error=error)


def list_shared_files():
    result = []
    folder = Path(app.config["UPLOAD_FOLDER"])
    for path in sorted(folder.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if path.is_file() and not path.name.startswith("."):
            stat = path.stat()
            result.append({
                "name": path.name,
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).astimezone().isoformat(timespec="minutes")
            })
    return result


@app.route("/s/<token>/api/files")
def api_files(token):
    return jsonify(files=list_shared_files())


@app.route("/s/<token>/api/upload", methods=["POST"])
def upload(token):
    uploaded = request.files.getlist("files")
    if not uploaded:
        return jsonify(error="Choose at least one file."), 400

    completed = []
    for item in uploaded:
        if not item or not item.filename:
            continue
        safe_name = secure_filename(item.filename)
        if not safe_name:
            continue
        destination = Path(app.config["UPLOAD_FOLDER"]) / safe_name
        # Avoid silently overwriting another user's file.
        stem, suffix = destination.stem, destination.suffix
        counter = 1
        while destination.exists():
            destination = Path(app.config["UPLOAD_FOLDER"]) / f"{stem}_{counter}{suffix}"
            counter += 1
        item.save(destination)
        size = destination.stat().st_size
        record_transfer(destination.name, size, "upload")
        completed.append({"name": destination.name, "size": size})

    if not completed:
        return jsonify(error="No valid files were uploaded."), 400
    return jsonify(message="Upload complete.", files=completed)


@app.route("/s/<token>/api/download/<path:filename>")
def download(token, filename):
    safe_name = secure_filename(filename)
    if not safe_name or safe_name != filename or "/" in filename or "\\" in filename:
        abort(404)
    path = (Path(app.config["UPLOAD_FOLDER"]) / safe_name).resolve()
    root = Path(app.config["UPLOAD_FOLDER"]).resolve()
    if path.parent != root or not path.is_file():
        abort(404)
    record_transfer(path.name, path.stat().st_size, "download")
    return send_file(path, as_attachment=True, download_name=path.name, conditional=True)


@app.route("/s/<token>/api/delete/<path:filename>", methods=["DELETE"])
def delete_file(token, filename):
    safe_name = secure_filename(filename)
    if not safe_name or safe_name != filename or "/" in filename or "\\" in filename:
        abort(404)
    path = (Path(app.config["UPLOAD_FOLDER"]) / safe_name).resolve()
    root = Path(app.config["UPLOAD_FOLDER"]).resolve()
    if path.parent != root or not path.is_file():
        abort(404)
    path.unlink()
    return jsonify(message=f"{safe_name} deleted.")


@app.route("/s/<token>/qr.png")
def qr_code(token):
    url = f"http://{get_lan_ip()}:{app.config['PORT']}/s/{ACCESS_TOKEN}"
    image = qrcode.make(url)
    from io import BytesIO
    output = BytesIO()
    image.save(output, format="PNG")
    output.seek(0)
    return send_file(output, mimetype="image/png", max_age=0)


@app.route("/s/<token>/api/stats")
def stats(token):
    files = list_shared_files()
    total = sum(item["size"] for item in files)
    with sqlite3.connect(DB_PATH) as db:
        count = db.execute("SELECT COUNT(*) FROM transfers").fetchone()[0]
        recent = db.execute(
            "SELECT filename,size,direction,device_ip,created_at FROM transfers ORDER BY id DESC LIMIT 12"
        ).fetchall()
    history = [
        {"filename": row[0], "size": row[1], "direction": row[2],
         "device": row[3], "created": row[4]}
        for row in recent
    ]
    return jsonify(file_count=len(files), total_bytes=total, transfer_count=count, history=history)


@app.context_processor
def inject_token():
    return {"access_token": ACCESS_TOKEN}


init_db()

if __name__ == "__main__":
    print("\n=== LAN SHARE ===")
    print(f"Host URL : http://127.0.0.1:{app.config['PORT']}/s/{ACCESS_TOKEN}")
    print(f"LAN URL  : http://{get_lan_ip()}:{app.config['PORT']}/s/{ACCESS_TOKEN}")
    if app.config.get("LAN_SHARE_PIN"):
        print("PIN authentication: enabled")
    else:
        print("PIN authentication: disabled (set LAN_SHARE_PIN in environment to enable)")
    print("Keep this server on a trusted private LAN. Do not port-forward it.\n")
    app.run(host="0.0.0.0", port=app.config["PORT"], threaded=True, debug=False)
