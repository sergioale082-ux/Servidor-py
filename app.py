import os, re
import yt_dlp
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.get("/")
def home():
    return "Story Saver Pro API ok"

def pick(e):
    ext = (e.get("ext") or "").lower()
    kind = "image" if ext in ("jpg", "jpeg", "png", "webp") else "video"
    return {"media_url": e.get("url"), "type": kind, "thumbnail": e.get("thumbnail")}

@app.get("/resolver")
def resolver():
    url = request.args.get("url", "")
    q = request.args.get("quality", "720")
    q = q if q in ("360", "480", "720", "1080") else "720"
    if not re.match(r"^https?://(www\.)?instagram\.com/", url):
        return jsonify(error="Só links do Instagram."), 400
    opts = {"quiet": True, "skip_download": True, "ignore_no_formats_error": True,
            "format": "best", "format_sort": ["res:" + q]}
    cookies = os.environ.get("COOKIES_FILE", "cookies.txt")
    if os.path.exists(cookies):
        opts["cookiefile"] = cookies
    try:
        with yt_dlp.YoutubeDL(opts) as y:
            info = y.extract_info(url, download=False)
    except Exception as e:
        return jsonify(error=str(e)[:300]), 502
    entries = info.get("entries")
    items = [pick(e) for e in entries if e and e.get("url")] if entries else [pick(info)]
    if not items or not items[0]["media_url"]:
        return jsonify(error="Nenhuma mídia encontrada nesse link."), 404
    return jsonify(items=items, **items[0])
