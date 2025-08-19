from zyte_api import ZyteAPI
from base64 import b64decode
from datetime import datetime
from zyte_api._errors import RequestError
import json
import os
from pathlib import Path

API_KEY = "5ef9a306cbb34a2cb8e5e50e6b182cea"   # ← don't commit this

client = ZyteAPI(api_key=API_KEY)

req = {
    "url": "https://play.google.com/store/apps/details?id=com.server.auditor.ssh.client&hl=en",

    # Browser rendering & HTML
    "browserHtml": True,
    "includeIframes": True,   # optional; screenshots include iframes anyway

    # Screenshot (full-page → JPEG only)
    "screenshot": True,
    "screenshotOptions": {"fullPage": True, "format": "jpeg"},

    # Simple actions: scroll to bottom, then pause a bit
    # "actions": [
    #     {"action": "scrollBottom"},
    #     {"action": "waitForTimeout", "timeout": 1500}
    # ],

    # # Capture background responses by URL pattern (add more patterns as needed)
    # "networkCapture": [
    #     {"filterType": "url", "value": "/batchexecute", "matchType": "contains", "httpResponseBody": True},
    #     {"filterType": "url", "value": "/api/",         "matchType": "contains", "httpResponseBody": True},
    # ],
}

try:
    resp = client.get(req)
except RequestError as e:
    print("Zyte RequestError:", e)
    raise

# Output dir
out = Path("out"); out.mkdir(exist_ok=True)

# Save screenshot
shot_b64 = resp.get("screenshot")
if shot_b64:
    (out / "screenshot_full.jpg").write_bytes(b64decode(shot_b64))

# Save rendered HTML
html = resp.get("browserHtml")
if html:
    (out / "browser.html").write_text(html, encoding="utf-8")

# Save full raw response (useful for debugging)
(out / "zyte_response.json").write_text(json.dumps(resp, indent=2, ensure_ascii=False), encoding="utf-8")

# Decode captured JSON (handles Google’s XSSI prefix)]}'
decoded_paths = []
for i, cap in enumerate(resp.get("networkCapture", []), start=1):
    body_b64 = cap.get("httpResponseBody")
    if not body_b64:
        continue
    raw = b64decode(body_b64)
    text = raw.decode("utf-8", errors="ignore")
    cleaned = text.lstrip(")]}'\n")
    try:
        data = json.loads(cleaned)
        p = out / f"capture_{i}.json"
        p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    except json.JSONDecodeError:
        p = out / f"capture_{i}.txt"
        p.write_text(text, encoding="utf-8")
    decoded_paths.append(str(p))

print("Wrote files:", {
    "screenshot": "out/screenshot_full.jpg",
    "html": "out/browser.html",
    "captures": decoded_paths,
})