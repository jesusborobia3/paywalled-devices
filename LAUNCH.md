# Launch kit (not published yet: phase 4c)

## Checklist before posting

- [ ] Create a public GitHub repo (account decision pending: phase 4c), push, and enable Pages ("GitHub Actions" source). `pages.yml` builds with `--repo-url` so the contribute links point to GitHub.
- [ ] Have at least 10 entries (now 7). Candidates: HP Instant Ink printers (cartridges blocked without subscription), BMW heated seats (subscription, later dropped), Peloton used-bike activation fee, iRobot / Roomba cloud features, Wyze / Ring camera history, Insteon (cloud shutdown 2022) and Revolv (shutdown 2016). Each needs two sources.
- [ ] Open the site from Pages on mobile and check search and filter.
- [ ] Open 3 or 4 "good first issue" issues, such as "Add HP Instant Ink" with the sources already linked, so the first contributors have an easy start.
- [ ] Read each subreddit's self-promotion rules on the day you post. r/selfhosted and r/homeassistant both limit self-promotion, so post as a contributor-wanted open dataset, not a product.

## Success threshold (2 weeks after posting)

> 100 GitHub stars **or** > 5 external PRs with new devices. Below that: archive it and write up the lessons.

## r/homeassistant

**Title:** I started an open list of devices that got paywalled or cloud-killed after purchase, plus the local alternative for each (myQ→ratgdo, Nest gen1/2→NoLongerEvil, Wemo→pywemo…)

**Body:**
Every time a maker pulls an API or puts a feature behind a subscription, the fix ends up scattered across threads here. I put the cases into one sourced list: what was locked, when, what it costs and which open project gets it back (full or partial).

- Each entry is a JSON file with at least one public source. "Verified" ones have two or more, usually including the maker's own page.
- It's a static site with no tracking and no affiliate links, and the raw data is available as JSON.
- It complements the HA Device Database: that one tracks whether a device works locally, while this one tracks paywalls added *after* purchase, including non-smart-home gear (fitness bikes, bassinets, embroidery machines).

It's small (7 devices). If you've been burned by one that's missing, a PR or even an issue with a link would help. Link: <URL>

## r/selfhosted

**Title:** Open dataset: hardware that lost features to a subscription or cloud shutdown after you bought it, and the self-hosted/open way back

**Body:**
Short version: a CC BY 4.0 list, one JSON file per device, with sources, the locked feature, the price and the open alternatives (firmware, replacement boards, local integrations). Built as a static page with no trackers, and the data is available as `devices.json` if you want to reuse it.

Current examples: Chamberlain myQ (API blocked → ratgdo), Echelon bikes (offline mode broken → QZ), Futurehome hub (subscription added → Home Assistant), Nest Learning gen1/2 (support ended → NoLongerEvil), Belkin Wemo (cloud ended → pywemo / HA).

Looking for more cases with sources. Link: <URL>

## Show HN

**Title:** Show HN: Paywalled Devices – hardware whose features got locked after purchase, and the way out

**Body:**
After the recent embroidery-machine Show HN, I wanted one place to look up "does this device have a paywall trap, and is there an open alternative?". I couldn't find a structured list: the GNU page is prose and the rest is news articles.

It's a static page built from one JSON file per device by a ~200-line Python script with no dependencies. CI validates each PR (schema, https sources, and verified entries need two distinct sources). The data is CC BY 4.0.

What I'd love from HN: missing cases (with a source), and opinions on the inclusion rule. Right now it's "locked or removed *after* purchase", plus devices that can't be used without a paid app you only find out about after buying. That second group is the fuzzy edge.

<URL>
