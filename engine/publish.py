"""Stage 'publish': title, description, hashtags and upload checklist."""
from __future__ import annotations
import json
import re
from pathlib import Path

def run(project: Path, board: dict, script: dict, research: dict) -> dict:
    subject = script.get("subject", board["title"])
    question = script.get("question", "What would make you take one more step?")
    tags = ["#" + re.sub(r"[^a-z0-9]", "", subject.lower())] + script.get("hashtags", []) + ["#animation", "#truestory", "#nevergiveup", "#shorts"]
    tags = list(dict.fromkeys(tags))[:6]
    sources = "\n".join(f"- {s['title']}: {s['url']} ({s.get('license', '')})" for s in research.get("sources", []))
    desc = (f"{script.get('summary', board['title'])}\n\n{question}\n\n"
            f"Original animation inspired by the true story of {subject}. Some scenes are imagined; characters are artistic depictions, not real footage.\n"
            f"Artwork was made with AI image tools and animated in code.\n\nSources:\n{sources}\n\n{' '.join(tags)}")
    data = {"title": board["title"], "title_alternatives": script.get("title_alternatives", []), "description": desc, "hashtags": tags,
            "settings": {"category": "Sports", "made_for_kids": False, "language": "en",
                         "altered_or_synthetic_content": "Clearly animated content does not require the label under current YouTube help pages; answer Yes if you add photorealistic material or AI music."},
            "music_track": (board.get("music") or {}).get("file"),
            "music_warning": "Licence not verified. Check the track (or replace it with a YouTube Audio Library track added in the app) before publishing."}
    (project / "publish.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
    (project / "publish.md").write_text(
        f"# Upload sheet\n\n**Title:** {data['title']}\n\n**Alternatives:** {', '.join(data['title_alternatives']) or '-'}\n\n"
        f"## Description\n\n{desc}\n\n## Settings\n- Category: Sports. Not made for kids. Language: English.\n- {data['settings']['altered_or_synthetic_content']}\n"
        f"- Thumbnail / first frame: thumbnail.jpg\n- Music: {data['music_track']}. {data['music_warning']}\n")
    return data
