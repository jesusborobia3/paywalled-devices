"""Validate data/ and build site/index.html.

Usage: python3 build.py           # validate + build
       python3 build.py --check   # validate only (for CI / PRs)
"""
import sys
from pdlib import ROOT, load_entries, render_page


def main(argv):
    try:
        entries = load_entries()
    except ValueError as e:
        print("Validation failed:\n" + str(e), file=sys.stderr)
        return 1
    print(f"{len(entries)} entries OK")
    if "--check" in argv:
        return 0
    template = (ROOT / "template.html").read_text(encoding="utf-8")
    out = ROOT / "site" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(render_page(entries, template), encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
