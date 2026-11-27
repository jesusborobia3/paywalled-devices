"""Shared logic: load, validate and render device entries.

Standard library only, so the repo has no dependencies.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"

CATEGORIES = {
    "smart-home", "fitness", "baby", "garage", "printer",
    "car", "craft", "camera", "audio", "other",
}
LOCK_TYPES = {
    "subscription",       # feature now needs a recurring payment
    "api-shutdown",       # third-party/local access removed, pushing paid partners
    "cloud-required",     # works only through a paid or closable cloud
    "feature-removed",    # feature taken away by firmware update
}
ALT_STATUS = {"full", "partial", "none"}

REQUIRED = {
    "id": str, "device": str, "maker": str, "category": str,
    "lock_type": str, "locked_feature": str, "sources": list,
    "alternatives": list, "verified": bool,
}
OPTIONAL = {"price": (str, type(None)), "since": (str, type(None)), "notes": (str, type(None))}

ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SINCE_RE = re.compile(r"^\d{4}(-\d{2})?$")


def validate_entry(entry, filename=None):
    """Return a list of error strings (empty means valid)."""
    errs = []
    if not isinstance(entry, dict):
        return ["entry is not an object"]
    for key, typ in REQUIRED.items():
        if key not in entry:
            errs.append(f"missing field '{key}'")
        elif not isinstance(entry[key], typ):
            errs.append(f"field '{key}' must be {typ.__name__}")
    for key, typ in OPTIONAL.items():
        if key in entry and not isinstance(entry[key], typ):
            errs.append(f"field '{key}' has wrong type")
    unknown = set(entry) - set(REQUIRED) - set(OPTIONAL)
    if unknown:
        errs.append(f"unknown fields: {sorted(unknown)}")
    if errs:
        return errs

    if not ID_RE.match(entry["id"]):
        errs.append("id must be kebab-case")
    if filename and Path(filename).stem != entry["id"]:
        errs.append("file name must match id")
    if entry["category"] not in CATEGORIES:
        errs.append(f"category must be one of {sorted(CATEGORIES)}")
    if entry["lock_type"] not in LOCK_TYPES:
        errs.append(f"lock_type must be one of {sorted(LOCK_TYPES)}")
    if entry.get("since") and not SINCE_RE.match(entry["since"]):
        errs.append("since must be YYYY or YYYY-MM")
    if not entry["sources"]:
        errs.append("at least one source is required")
    if entry["verified"] and len(set(entry["sources"])) < 2:
        errs.append("verified entries need at least two distinct sources")
    for s in entry["sources"]:
        if not (isinstance(s, str) and s.startswith("https://")):
            errs.append(f"source must be an https URL: {s!r}")
    for alt in entry["alternatives"]:
        if not isinstance(alt, dict):
            errs.append("alternative must be an object")
            continue
        for k in ("name", "url", "status"):
            if not isinstance(alt.get(k), str):
                errs.append(f"alternative missing '{k}'")
        if alt.get("status") not in ALT_STATUS:
            errs.append(f"alternative status must be one of {sorted(ALT_STATUS)}")
        if isinstance(alt.get("url"), str) and not alt["url"].startswith("https://"):
            errs.append("alternative url must be https")
    return errs


def load_entries(data_dir=DATA_DIR):
    """Load all entries; raise ValueError listing every problem found."""
    entries, problems, seen = [], [], set()
    for path in sorted(Path(data_dir).glob("*.json")):
        try:
            entry = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            problems.append(f"{path.name}: invalid JSON ({e})")
            continue
        for err in validate_entry(entry, path.name):
            problems.append(f"{path.name}: {err}")
        if isinstance(entry, dict) and entry.get("id") in seen:
            problems.append(f"{path.name}: duplicate id")
        if isinstance(entry, dict):
            seen.add(entry.get("id"))
        entries.append(entry)
    if problems:
        raise ValueError("\n".join(problems))
    return sorted(entries, key=lambda e: (e["category"], e["maker"].lower(), e["device"].lower()))


def _e(text):
    return html.escape(text or "", quote=True)


DEFAULT_CONTRIB = "CONTRIBUTING.txt"


def contrib_url(repo_url=None):
    """Where 'add a device' links point: the repo on GitHub, or a local copy."""
    if repo_url:
        return repo_url.rstrip("/") + "/blob/main/CONTRIBUTING.md"
    return DEFAULT_CONTRIB


def render_card(entry, contrib=DEFAULT_CONTRIB):
    alts = entry["alternatives"]
    if alts:
        alt_html = "".join(
            f'<li><a href="{_e(a["url"])}" rel="noopener">{_e(a["name"])}</a>'
            f' <span class="alt-{_e(a["status"])}">{_e(a["status"])}</span></li>'
            for a in alts
        )
    else:
        alt_html = f'<li class="alt-none">No known alternative yet - <a href="{_e(contrib)}">add one</a></li>'
    srcs = " ".join(
        f'<a href="{_e(s)}" rel="noopener">[{i}]</a>' for i, s in enumerate(entry["sources"], 1)
    )
    meta = " · ".join(x for x in (_e(entry.get("price")), _e(entry.get("since"))) if x)
    unverified = "" if entry["verified"] else '<span class="unverified">unverified</span>'
    search = _e(" ".join([entry["device"], entry["maker"], entry["category"], entry["locked_feature"]]).lower())
    return (
        f'<article class="card" id="{_e(entry["id"])}" data-category="{_e(entry["category"])}" data-search="{search}">'
        f'<h2>{_e(entry["maker"])} — {_e(entry["device"])} {unverified}</h2>'
        f'<p class="tags"><span>{_e(entry["category"])}</span><span>{_e(entry["lock_type"])}</span></p>'
        f'<p><strong>Locked:</strong> {_e(entry["locked_feature"])}</p>'
        + (f'<p class="meta">{meta}</p>' if meta else "")
        + (f'<p class="notes">{_e(entry.get("notes"))}</p>' if entry.get("notes") else "")
        + f'<h3>Way out</h3><ul>{alt_html}</ul>'
        f'<p class="sources">Sources: {srcs}</p></article>'
    )


def render_page(entries, template, contrib=DEFAULT_CONTRIB):
    cats = sorted({e["category"] for e in entries})
    options = "".join(f'<option value="{_e(c)}">{_e(c)}</option>' for c in cats)
    cards = "\n".join(render_card(e, contrib) for e in entries)
    return (template.replace("{{COUNT}}", str(len(entries)))
                    .replace("{{OPTIONS}}", options)
                    .replace("{{CARDS}}", cards)
                    .replace("{{CONTRIB}}", _e(contrib)))
