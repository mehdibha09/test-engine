"""Stage 'script': story beats with on-screen lines, narration and claims quoted from the research.

Two writers:
  * LLM (any OpenAI-compatible endpoint, e.g. a free local Ollama) when LLM_BASE_URL is set;
  * an extractive draft otherwise. It is a starting point: edit script.json, then re-run from 'storyboard'.
Claims must quote the source text exactly; QC fails the video otherwise."""
from __future__ import annotations
import json
import os
import re
from pathlib import Path

import requests

KINDS = ["hook", "setup", "struggle", "low", "temptation", "decision", "slam", "montage", "number", "climax", "payoff", "outro"]

PROMPT = """You write 35-45 second vertical animated stories with no filler. Return JSON only:
{"title": "3-5 words, Title Case", "subject": "...", "beats": [{"kind": one of %s, "text": ["on-screen line", ...] (max 3 lines of 1-3 words, may be empty),
"narration": "one sentence, max 14 words", "claims": [{"text": "fact shown or spoken", "source": "s1", "quote": "EXACT substring of the source"}]}]}
Rules: beat 1 is a hook question or tension claim under 6 words; 8 to 12 beats; end with a 2-3 word rule that echoes the hook.
Use only facts found in the source. SOURCE s1:\n%s"""

def llm(research: dict) -> dict:
    base = os.environ["LLM_BASE_URL"].rstrip("/")
    r = requests.post(f"{base}/chat/completions", timeout=300,
                      headers={"Authorization": f"Bearer {os.environ.get('LLM_API_KEY', 'none')}"},
                      json={"model": os.environ.get("LLM_MODEL", "llama3.1"), "temperature": .7, "response_format": {"type": "json_object"},
                            "messages": [{"role": "user", "content": PROMPT % (KINDS, research["sources"][0]["text"][:14000])}]})
    r.raise_for_status()
    return json.loads(r.json()["choices"][0]["message"]["content"])

def sentences(text: str) -> list[str]:
    body = re.sub(r"==+[^=]+==+", " ", text)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", body) if 30 < len(s.strip()) < 220 and "\n" not in s.strip()]

def draft(research: dict) -> dict:
    src = research["sources"][0]
    name = re.sub(r"\s*\(.*\)", "", src["title"])
    pool = sentences(src["text"])
    def pick(pattern, used):
        for s in pool:
            if s not in used and re.search(pattern, s, re.I):
                used.add(s); return s
        for s in pool:
            if s not in used:
                used.add(s); return s
        return name
    used: set = set()
    plan = [("setup", r"born|began|grew up|childhood", ["WHERE IT", "STARTED"]),
            ("struggle", r"injur|ill|poor|lost|failed|rejected|struggl|disease|accident", ["THEN IT", "GOT HARD"]),
            ("low", r"could not|never|unable|quit|fell|broke", ["THE LOW", "POINT"]),
            ("decision", r"decided|continued|returned|despite|again", []),
            ("climax", r"won|record|first|champion|summit|finished", []),
            ("payoff", r"became|award|legacy|remember|inspir", ["*KEEP", "*GOING"])]
    beats = [{"kind": "hook", "text": ["WHY DIDN'T", "THEY", "*STOP?"], "narration": "Why didn't they stop?", "claims": []}]
    for kind, pat, lines in plan:
        s = pick(pat, used)
        words = s.split()
        beats.append({"kind": kind, "text": lines, "narration": " ".join(words[:18]).rstrip(",;:") + ("." if len(words) > 18 else ""),
                      "claims": [{"text": s, "source": src["id"], "quote": s}]})
    beats.insert(5, {"kind": "slam", "text": ["NEVER", "GIVE", "UP"], "narration": "", "claims": []})
    return {"title": "Not Done Yet", "subject": name, "needs_review": True, "beats": beats}

def run(research: dict, project: Path, force=False) -> dict:
    path = project / "script.json"
    if path.exists() and not force:
        return json.loads(path.read_text())
    data = llm(research) if os.environ.get("LLM_BASE_URL") else draft(research)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False))
    return data
