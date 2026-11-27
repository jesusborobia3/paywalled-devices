"""Validate data/ and build site/index.html.

Usage: python3 build.py                      # validate + build (links to a local CONTRIBUTING copy)
       python3 build.py --repo-url URL       # links point to URL/blob/main/CONTRIBUTING.md
       python3 build.py --check              # validate only (for CI / PRs)
"""
import json
import shutil
import sys
from pdlib import ROOT, DEFAULT_CONTRIB, contrib_url, load_entries, render_page


def parse_repo_url(argv):
    if "--repo-url" in argv:
        i = argv.index("--repo-url")
        if i + 1 >= len(argv) or not argv[i + 1].startswith("https://"):
            raise SystemExit("--repo-url needs an https URL")
        return argv[i + 1]
    return None


def main(argv):
    try:
        entries = load_entries()
    except ValueError as e:
        print("Validation failed:\n" + str(e), file=sys.stderr)
        return 1
    verified = sum(1 for e in entries if e["verified"])
    print(f"{len(entries)} entries OK ({verified} verified)")
    if "--check" in argv:
        return 0
    repo_url = parse_repo_url(argv)
    template = (ROOT / "template.html").read_text(encoding="utf-8")
    out_dir = ROOT / "site"
    out_dir.mkdir(exist_ok=True)
    contrib = contrib_url(repo_url)
    if not repo_url:
        # .txt so any static host serves it as readable text
        shutil.copyfile(ROOT / "CONTRIBUTING.md", out_dir / DEFAULT_CONTRIB)
    out = out_dir / "index.html"
    out.write_text(render_page(entries, template, contrib), encoding="utf-8")
    (out_dir / "devices.json").write_text(
        json.dumps(entries, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)} + site/devices.json (contribute link: {contrib})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
