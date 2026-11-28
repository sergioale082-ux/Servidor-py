import os, re
import yt_dlp
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.get("/")
def home():
    return "Story Saver Pro API ok"

@app.get("/resolver")
def resolver():
    url = request.args.get("url", "")
    q = request.args.get("quality", "720")
    q = q if q in ("360", "480", "720", "1080") else "720"
    if not re.match(r"^https?://(www\.)?instagram\.com/", url):
        return jsonify(error="Só links do Instagram."), 400
    opts = {"quiet": True, "noplaylist": True, "skip_download": True,
            "format": "best", "format_sort": ["res:" + q]}
    cookies = os.environ.get("COOKIES_FILE", "cookies.txt")
    if os.path.exists(cookies):
        opts["cookiefile"] = cookies
    try:
        with yt_dlp.YoutubeDL(opts) as y:
            info = y.extract_info(url, download=False)
        if "entries" in info and info["entries"]:
            info = info["entries"][0]
    except Exception as e:
        return jsonify(error=str(e)[:300]), 502
    ext = (info.get("ext") or "").lower()
    kind = "image" if ext in ("jpg", "jpeg", "png", "webp") else "video"
    return jsonify(media_url=info.get("url"), type=kind, thumbnail=info.get("thumbnail"))
