"""Stage 'research': collect source text with URLs so every on-screen claim can be checked."""
from __future__ import annotations
import datetime as dt
import json
from pathlib import Path

import requests

UA = {"User-Agent": "shorts-engine/1.0 (https://github.com/mehdibha09/test-engine)"}
API = "https://en.wikipedia.org/w/api.php"

def wikipedia(topic: str) -> dict:
    hits = requests.get(API, headers=UA, timeout=30, params={"action": "query", "list": "search", "srsearch": topic, "format": "json", "srlimit": 3}).json()["query"]["search"]
    if not hits:
        raise RuntimeError(f"no Wikipedia article found for {topic!r}")
    title = hits[0]["title"]
    page = next(iter(requests.get(API, headers=UA, timeout=30, params={"action": "query", "prop": "extracts|info", "inprop": "url",
                "explaintext": 1, "titles": title, "format": "json", "redirects": 1}).json()["query"]["pages"].values()))
    return {"id": "s1", "title": page["title"], "url": page["fullurl"], "license": "CC BY-SA 4.0",
            "retrieved": dt.date.today().isoformat(), "text": page["extract"]}

def run(topic: str, project: Path, force=False) -> dict:
    path = project / "research.json"
    if path.exists() and not force:
        return json.loads(path.read_text())
    data = {"topic": topic, "sources": [wikipedia(topic)]}
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False))
    return data
