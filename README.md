# Paywalled Devices

A sourced, community-maintained directory of **hardware whose features were locked behind a subscription, a paid cloud or a closed API _after_ people bought it** — and the open alternatives (firmware, boards, apps) that get those features back.

Why: the cases are scattered across news articles, Reddit threads and the GNU prose list. There is no structured place to check "does this device have a paywall trap, and is there a way out?" before buying or after being burned.

Related but different: the [Home Assistant Device Database](https://www.home-assistant.io/blog/2026/02/02/about-device-database/) tracks whether devices work locally; this list tracks **paywalls added after purchase**, across all categories (fitness, baby gear, craft machines, printers, cars…).

## How it works

- One JSON file per device in `data/` (file name = `id`).
- `python3 build.py` validates every entry and writes `site/index.html` (static, no JS framework, no tracking) and `site/devices.json` (all entries, for reuse).
- `python3 build.py --check` only validates (run it in CI on pull requests).
- No dependencies: Python 3.10+ standard library.

## Entry format

```json
{
  "id": "maker-device",
  "device": "Device name",
  "maker": "Manufacturer",
  "category": "smart-home | fitness | baby | garage | printer | car | craft | camera | audio | other",
  "lock_type": "subscription | api-shutdown | cloud-required | feature-removed",
  "locked_feature": "What was taken away or paywalled",
  "price": "$X/month or null",
  "since": "YYYY or YYYY-MM or null",
  "notes": "optional or null",
  "alternatives": [{"name": "...", "url": "https://...", "status": "full | partial | none"}],
  "sources": ["https://... (at least one public source)"],
  "verified": false
}
```

`verified: true` requires at least two distinct sources (the validator enforces it), ideally one primary: maker announcement, support page, ToS change or official forum.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Related

- [data-act-access](https://github.com/jesusborobia3/data-act-access): how to get your device data from each maker under the EU Data Act.

## Licence

Code: MIT. Data: CC BY 4.0. See [CONTRIBUTING.md](CONTRIBUTING.md) to add a device.
