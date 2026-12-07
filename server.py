"""
Сервери хурд барои санҷиши зинда (ник)-и бозингар дар Mini App.
Калиди Donatix дар ин ҷо, НА дар index.html — то касе онро набинад.

Насб (дар Render.com, ройгон):
1. Репозиторийи ҷудогона дар GitHub созед ва ин файл + requirements.txt-ро гузоред.
2. Render.com -> New -> Web Service -> репозиторийро интихоб кунед.
3. Build command: pip install -r requirements.txt
   Start command: python server.py
4. Environment -> Add Environment Variable:
   DONATIX_API_KEY = калиди_воқеии_шумо
5. Deploy. Суроғаи сервер (масалан https://xxxx.onrender.com)-ро нигоҳ доред.
"""
import json
import os
import urllib.error
import urllib.request

from flask import Flask, jsonify, request

app = Flask(__name__)

DONATIX_API_KEY = os.environ.get("DONATIX_API_KEY", "")
DONATIX_BASE = "https://donatix.tj/api/v1"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

# Ҳамон product_id-ҳое, ки дар bot.py (DONATIX_IDS) ҳастанд. Агар он ҷо тағйир ёбад, ин ҷо ҳам нав кунед.
DONATIX_IDS = {
    "ffc": ["topup-82e660f5e5", "topup-c6258ebfb2", "topup-59f4f54730", "topup-52590ebdb3",
            "topup-c87fc0f29a", "topup-367a0dd4de", "topup-15c5b26dba", "topup-8e6e0598f8", "topup-b77065f769"],
    "ffi": ["topup-55ca3e1bd7", "topup-b536968fbf", "topup-ebacb74ef2", "topup-a2f2b0549d", "topup-5038fd3771", "topup-f0e043e143"],
    "pubg": ["topup-1ae33f46e3", "topup-2af86c1e03", "topup-9945ca95fe", "topup-542ac8c4e4", "topup-cedb275eea", "topup-ba75863c4f"],
}
FIELD = {"ffc": "player_id", "ffi": "player_id", "pubg": "player_id"}


@app.after_request
def cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "*"
    return resp


@app.route("/")
def health():
    return jsonify(ok=True, configured=bool(DONATIX_API_KEY))


@app.route("/check")
def check():
    key = request.args.get("key", "")
    pid = (request.args.get("pid") or "").strip()[:100]
    try:
        idx = int(request.args.get("idx", "-1"))
    except ValueError:
        return jsonify(ok=False, error="bad_idx"), 400
    if not DONATIX_API_KEY:
        return jsonify(ok=False, error="not_configured")
    ids = DONATIX_IDS.get(key) or []
    if idx < 0 or idx >= len(ids) or not ids[idx] or not pid:
        return jsonify(ok=False, error="unsupported")
    body = json.dumps({"product_id": ids[idx], "fields": {FIELD.get(key, "player_id"): pid}}).encode()
    req = urllib.request.Request(f"{DONATIX_BASE}/accounts/check", data=body, method="POST",
                                  headers={"X-API-Key": DONATIX_API_KEY, "Content-Type": "application/json", "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        return jsonify(ok=False, error=f"http_{e.code}")
    except Exception as e:
        return jsonify(ok=False, error=str(e))
    return jsonify(ok=bool(data.get("ok")), valid=bool(data.get("valid")), name=data.get("player_name"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
