"""Offline HTML renderer. Input uses the schema in docs/CONTRACT.md."""
import base64
import hashlib
import json
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FIELDS = {
    "people": "name aliases birth death photo",
    "sources": "title kind locator url path accessed transcription translation origin",
    "claims": "person text status sources reasoning date place lat lon approximate jurisdiction modern_place boundary kind conflicts",
    "relations": "a b kind status sources reasoning conflicts",
    "leads": "title next state priority dependency sources reason person assessment",
    "hypotheses": "title lead evidence contrary next",
    "archives": "title years gaps access jurisdiction languages",
    "events": "lead source side start end step outcome result sources",
    "tasks": "lead source side start end step state cursor",
    "notes": "title text kind",
    "changes": "text date",
}
SHARED = {
    "people": "name",
    "sources": "title kind locator",
    "claims": "person text status sources reasoning date place kind conflicts",
    "relations": "a b kind status sources reasoning conflicts",
}
# Translations must never override relationship references, links or status.
TRANSLATABLE = set("name aliases locator title text reasoning place conflicts next reason dependency evidence contrary years gaps access jurisdiction languages result modern_place".split())


def _attachment(value):
    """Resolve both legacy filenames and journal-relative paths once."""
    if not isinstance(value, str) or not value or ":" in value:
        return None
    raw = value.replace(chr(92), "/")
    parts = [part for part in raw.split("/") if part not in ("", ".")]
    if (raw.startswith("/") or not parts or ".." in parts or
            any(ord(c) < 32 or ord(c) == 127 for c in raw)):
        return None
    if parts[0] != "Research":
        parts.insert(0, "Research")
    return "/".join(parts) if len(parts) > 1 else None


def _select(data, public, maps, context):
    out = {}
    for kind, fields in (SHARED if public else FIELDS).items():
        rows = out[kind] = []
        for row in data.get(kind, ()):
            if public and (row.get("public") is not True or row.get("review_needed") or
                           (kind == "people" and row.get("living") is not False)):
                continue
            if kind in ("claims", "notes") and row.get("kind") == "context" and not context:
                continue
            if kind == "notes" and row.get("kind") in ("interview", "context", "question"):
                continue  # Keep raw interviews and unsourced context out of the artifact.
            allowed = set(fields.split()) | {"id"}
            if not maps:
                allowed -= {"lat", "lon", "approximate", "boundary"}
            item = {k: row[k] for k in sorted(allowed) if k in row}
            if public:
                for field, value in item.items():
                    if field == "sources":
                        if isinstance(value, list) and all(isinstance(i, str) for i in value):
                            continue
                    elif value is None or isinstance(value, (str, int, float)):
                        continue
                    raise ValueError(f"Unexpected nested field in sharing candidate: {kind}.{field}")
            for field in ("path", "photo"):
                if field in item:
                    path = _attachment(item.pop(field))
                    if path:
                        item[field] = path
            if not public and kind in SHARED and "historyKey" in data and "history" in row:
                item["history"] = row["history"]
            if not public and kind=="sources":
                for k in ("document_type","place","archive","date","reading","gallery","examined","subjects"):
                    if k in row:
                        item[k]=row[k]
                pages={}
                if row.get("volume"):
                    item["volume"]=_attachment(row["volume"])
                for page in [*row.get("attachments",[]),row]:
                    path=_attachment(page.get("path"))
                    if not path or not path.lower().endswith((".jpg",".jpeg",".webp",".png",".gif",".avif",".pdf")):
                        continue
                    key=page.get("sha256") or path
                    entry=pages.setdefault(key,dict(path=path,captions=[]))
                    if type(page.get("page")) is int:
                        entry["page"]=page["page"]
                    if page.get("caption") and page["caption"] not in entry["captions"]:
                        entry["captions"].append(page["caption"])
                if pages:
                    item["pages"]=list(pages.values())
            if not public and row.get("review_needed"):
                item["review_needed"] = True
            if not public and isinstance(row.get("translations"), dict):
                item["translations"] = {
                    code: {k: v for k, v in translation.items() if k in TRANSLATABLE & allowed}
                    for code, translation in row["translations"].items()
                    if code in ("en", "ru", "he") and isinstance(translation, dict)
                }
            rows.append(item)
    people = {row["id"] for row in out["people"]}
    sources = {row["id"] for row in out["sources"]}
    for k, keys in (("claims", ("person",)), ("relations", ("a", "b"))):
        out[k] = [row for row in out[k]
                  if all(row.get(p) in people for p in keys) and
                  (not public or (row.get("sources") and set(row["sources"]) <= sources))]
    if public:
        cited = {s for k in ("claims", "relations") for row in out[k] for s in row["sources"]}
        out["sources"] = [s for s in out["sources"] if s["id"] in cited]
    elif "historyKey" in data:
        out["historyKey"] = data["historyKey"]
    return out


def _json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace(
        "&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")


def _hash(value):
    return base64.b64encode(hashlib.sha256(value.encode("utf-8")).digest()).decode("ascii")


def build(data, lang="en", maps=False, context=False, public=False,
          focus=None, scope="full", compact=False, draft=False, evidence_index=False):
    """Render a private working reference or an explicitly approved public subset.

    The caller must vet free text before sharing and audit the returned artifact.
    Private attachments are journal-relative, beneath the Research/ folder.
    """
    titles = {"en": "Family archive", "ru": "Семейный архив", "he": "ארכיון משפחתי"}
    if lang not in titles:
        raise ValueError("Supported languages: en, ru, he")
    css = (ASSETS / "viewer.css").read_text(encoding="utf-8")
    script = (ASSETS / "viewer.js").read_text(encoding="utf-8")
    if scope not in ("full", "person", "branch"):
        raise ValueError("Expected print scope full, person or branch")
    rows = _select(data, public, maps, context)
    if focus is not None and not any(p["id"] == focus for p in rows["people"]):
        raise ValueError("Choose a focus person present in this edition")
    if scope != "full" and not rows["people"]:
        raise ValueError("The selected print scope requires a person")
    payload = _json(rows)
    # Keep settings separate so even a configured private focus cannot leak via
    # public metadata. Scope limits print output, not the data embedded in HTML.
    config = dict(focus=focus, scope=scope, compact=bool(compact))
    if evidence_index and not public:
        config["evidenceIndex"] = True
    settings = _json(config)
    notice = ""
    if draft and not public:
        message = {
            "en": "Private draft · Research is paused. In chat, say “Start research”, “Keep adding details” or “Save for later”.",
            "ru": "Личный черновик · Поиск приостановлен. Напишите в чате «Начать поиск», «Добавить сведения» или «Сохранить на потом».",
            "he": "טיוטה פרטית · המחקר מושהה. כתבו בצ׳אט ״להתחיל במחקר״, ״להוסיף פרטים״ או ״לשמור להמשך״.",
        }[lang]
        notice = f'<aside class="intake-notice">{message}</aside>'
    images = "'none'" if public else "'self' file:"
    policy = (f"default-src 'none'; img-src {images}; script-src 'sha256-{_hash(script)}'; "
              f"style-src 'sha256-{_hash(css)}'; base-uri 'none'; form-action 'none'; object-src 'none'")
    return f"""<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang == 'he' else 'ltr'}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{policy}">
<meta name="referrer" content="no-referrer">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titles[lang]}</title>
<style>{css}</style>
</head>
<body data-public="{int(public)}" data-maps="{int(maps and not public)}">
<noscript>JavaScript required · Включите JavaScript · יש להפעיל JavaScript</noscript>
{notice}<header></header>
<main></main>
<div id="paper"></div>
<script id="family-data" type="application/json">{payload}</script>
<script id="view-settings" type="application/json">{settings}</script>
<script>{script}</script>
</body>
</html>
"""
