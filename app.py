#!/usr/bin/env python3
"""
FileHub - Simple local network file sharing
Run this script and share files with anyone on your WiFi network.
"""

import os
import socket
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, send_from_directory, redirect, url_for, flash
from werkzeug.utils import secure_filename
from zeroconf import ServiceInfo, Zeroconf

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Track connected devices
connected_devices = {}  # {ip: {"last_seen": timestamp, "user_agent": str}}

# Configuration
SHARED_FOLDER = Path(__file__).parent / "shared_files"
SHARED_FOLDER.mkdir(exist_ok=True)

# Allow all file types (you can restrict this if needed)
ALLOWED_EXTENSIONS = None  # None means all extensions allowed


def get_local_ip():
    """Get the local IP address of this machine."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def get_file_size(filepath):
    """Get human-readable file size."""
    size = os.path.getsize(filepath)
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


@app.before_request
def track_device():
    """Track connected devices."""
    ip = request.remote_addr
    user_agent = request.headers.get("User-Agent", "Unknown")
    # Simplify user agent to device type
    if "iPhone" in user_agent:
        device = "iPhone"
    elif "iPad" in user_agent:
        device = "iPad"
    elif "Android" in user_agent:
        device = "Android"
    elif "Mac" in user_agent:
        device = "Mac"
    elif "Windows" in user_agent:
        device = "Windows"
    elif "Linux" in user_agent:
        device = "Linux"
    else:
        device = "Unknown"

    connected_devices[ip] = {
        "last_seen": datetime.now(),
        "device": device
    }


@app.route("/")
def index():
    """Main page showing shared files and upload form."""
    files = []
    for f in SHARED_FOLDER.iterdir():
        if f.is_file():
            files.append({
                "name": f.name,
                "size": get_file_size(f)
            })
    files.sort(key=lambda x: x["name"].lower())

    # Get active devices (seen in last 5 minutes)
    now = datetime.now()
    active_devices = []
    for ip, info in connected_devices.items():
        time_diff = (now - info["last_seen"]).total_seconds()
        if time_diff < 300:  # 5 minutes
            active_devices.append({
                "ip": ip,
                "device": info["device"],
                "last_seen": "Just now" if time_diff < 60 else f"{int(time_diff // 60)}m ago"
            })

    return render_template("index.html", files=files, devices=active_devices)


@app.route("/upload", methods=["POST"])
def upload():
    """Handle file uploads."""
    if "file" not in request.files:
        flash("No file selected", "error")
        return redirect(url_for("index"))

    file = request.files["file"]
    if file.filename == "":
        flash("No file selected", "error")
        return redirect(url_for("index"))

    filename = secure_filename(file.filename)
    if not filename:
        flash("Invalid filename", "error")
        return redirect(url_for("index"))

    filepath = SHARED_FOLDER / filename
    file.save(filepath)
    flash(f"Uploaded: {filename}", "success")
    return redirect(url_for("index"))


@app.route("/download/<filename>")
def download(filename):
    """Download a shared file."""
    return send_from_directory(SHARED_FOLDER, filename, as_attachment=True)


@app.route("/delete/<filename>", methods=["POST"])
def delete(filename):
    """Delete a shared file."""
    filepath = SHARED_FOLDER / secure_filename(filename)
    if filepath.exists():
        filepath.unlink()
        flash(f"Deleted: {filename}", "success")
    else:
        flash("File not found", "error")
    return redirect(url_for("index"))


def register_mdns(port):
    """Register mDNS service for friendly local URL."""
    local_ip = get_local_ip()

    service_info = ServiceInfo(
        "_http._tcp.local.",
        "FileHub._http._tcp.local.",
        addresses=[socket.inet_aton(local_ip)],
        port=port,
        properties={"path": "/"},
        server="filehub.local.",
    )

    zeroconf = Zeroconf()
    zeroconf.register_service(service_info)
    return zeroconf, service_info


def main():
    port = 8080
    local_ip = get_local_ip()

    # Register mDNS
    print("Starting FileHub...")
    zeroconf, service_info = register_mdns(port)

    print("\n" + "=" * 50)
    print("FileHub is running!")
    print("=" * 50)
    print(f"\nAccess via:")
    print(f"  http://filehub.local:{port}")
    print(f"  http://{local_ip}:{port}")
    print(f"\nShared folder: {SHARED_FOLDER.absolute()}")
    print("\nPress Ctrl+C to stop")
    print("=" * 50 + "\n")

    try:
        app.run(host="0.0.0.0", port=port, debug=False)
    finally:
        zeroconf.unregister_service(service_info)
        zeroconf.close()


if __name__ == "__main__":
    main()
