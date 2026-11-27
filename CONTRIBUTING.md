# Adding a device

1. Copy any file in `data/` to `data/<maker>-<device>.json` (kebab-case; must equal `id`).
2. Fill every field. Unknown price/date → `null`, not a guess.
3. Add at least one **public https source**. Opinion posts alone are not enough.
4. Set `verified` to `true` only with at least two distinct sources, ideally one primary (maker page, announcement, ToS). The validator rejects `verified: true` with a single source.
5. Alternatives: `full` = the locked feature works again without paying; `partial` = some of it, or requires replacing part of the hardware; leave the list empty if none exists yet.
6. Run `python3 build.py --check` and open a pull request.

Keep it factual. No accusations beyond what the sources say. No instructions that bypass DRM or break the law where you live — link to the alternative project instead.
