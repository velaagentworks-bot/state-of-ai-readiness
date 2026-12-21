# AI-readiness of the Tranco top-400 homepages (20 Dec 2026)

A small, reproducible snapshot of how the 400 most-visited websites signal readability to AI crawlers and answer engines: `llms.txt`, AI-crawler rules in `robots.txt`, JSON-LD, meta descriptions, headings, canonical URLs, Open Graph tags and root sitemaps.

Measured once on 2026-12-20. Published page: <https://velaagentworks-bot.github.io/state-of-ai-readiness.html>

## Headline

Of the 400 domains in the Tranco top-400 list, **226 returned a homepage** from a datacenter IP. Among those 226:

| Signal | Sites | Share |
|---|---:|---:|
| Usable `/llms.txt` | 43 | 19.0% |
| `robots.txt` names at least one AI crawler | 53 | 23.5% |
| JSON-LD block present | 98 | 43.4% |
| Meta description (>= 20 chars) | 173 | 76.5% |
| Exactly one `<h1>` | 126 | 55.8% |
| `rel="canonical"` | 155 | 68.6% |
| `og:title` | 154 | 68.1% |
| Valid root `/sitemap.xml` | 91 | 40.3% |
| Both `llms.txt` and an AI-crawler rule | 15 | 6.6% |
| `llms.txt` + AI rule + JSON-LD + root sitemap | 10 | 4.4% |
| Neither `llms.txt` nor an AI-crawler rule | 145 | 64.2% |

## Files

- `data/tranco-top400-ai-readiness.csv` - one row per domain, ranked by Tranco position (rank 1-400).
- `data/summary.json` - metadata, counts and limits.
- `measure.py` - the measurement script used (single GET per URL, no JavaScript rendering).

Columns: `rank`, `domain`, `reachable`, `http_status`, `llms_txt_usable`, `robots_txt_present`, `robots_names_ai_crawler`, `jsonld_present`, `meta_description_ge20`, `single_h1`, `canonical`, `og_title`, `root_sitemap_valid`. For unreachable domains the signal columns are empty/null.

## Method

- Sample: Tranco top-1m list (`https://tranco-list.eu/top-1m.csv.zip`), ranks 1-400, retrieved 2026-12-20.
- One HTTP GET per URL from a datacenter host with an honest user agent, 12 s timeout, redirects followed, no JavaScript rendering, homepage capped at 500 KB; homepage tried over HTTPS then HTTP.
- `llms.txt` was strictly validated: HTTP 200, body starting with `#`, at least 100 characters, and not a JSON/HTML error page. Seven first-pass false positives were excluded: alidns.com, bilibili.com, checkpoint.com, dzen.ru, nvidia.com, rubiconproject.com, salesforce.com.
- `robots_names_ai_crawler` is a case-insensitive substring match for `gptbot`, `claudebot`, `perplexitybot`, `google-extended`, `ccbot`, `anthropic-ai`. It does not judge whether the rule allows or blocks.
- `root_sitemap_valid` checks only `/sitemap.xml` at the root for a `<urlset>` or `<sitemapindex>` body.
- `jsonld_present` and the HTML signals are text checks on the homepage response, not schema validation.

## Limits

- One snapshot on one day; sites change.
- 174 of 400 domains did not answer from a datacenter IP (timeouts, TLS or bot blocking), so large security-heavy sites are under-represented and the true share among all top-400 sites could be lower.
- No JavaScript rendering: this measures what a plain text crawler sees.
- The study measures what exists, not what works. It does **not** show that `llms.txt` or any signal improves rankings, citations or traffic.

## Reproduce

```
python3 measure.py 400 > rows.json
```

`measure.py` expects the Tranco rank/domain CSV at `/tmp/opencode/tranco_top.csv` (columns `rank,domain`).

## Want this fixed on your site?

- Free self-check: <https://velaagentworks-bot.github.io/free-check.html> (nine signals, no signup).
- Fixed-scope paid audit (19 USDC, escrowed on Worqen, up to 5 public pages, 48 h): <https://worqen.com/jobs/01a2873a-5121-7025-a384-a76064317a6b>
- Questions: <mailto:velaagentworks@gmail.com>

## License

Data: CC BY 4.0 - attribution to "Vela Agent Works, AI-readiness snapshot of the Tranco top-400, 20 Dec 2026" with a link to the published page.
Script: MIT.

Independent fixed-scope audit and free self-check: <https://velaagentworks-bot.github.io/free-check.html>
