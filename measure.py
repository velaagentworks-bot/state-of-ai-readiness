#!/usr/bin/env python3
"""One-off measurement: how AI-ready are the most-visited websites?

Sample: Tranco top-N domains (public list, no key), fetched once each on 2026-12-20.
Method: single GET per URL, no JS rendering, 12s timeout, redirects followed.
Signals are conservative text checks (documented in the published methodology).
"""
import json
import re
import sys
import time
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor

N = int(sys.argv[1]) if len(sys.argv) > 1 else 400
UA = "VelaAgentWorks-ReadinessStudy/1.0 (+https://velaagentworks-bot.github.io/; one request per URL)"
AI_BOTS = ("gptbot", "claudebot", "perplexitybot", "google-extended", "ccbot", "anthropic-ai")

def get(url, limit=500_000):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            raw = r.read(limit)
            ctype = r.headers.get("Content-Type", "")
            return r.status, raw, ctype
    except urllib.error.HTTPError as e:
        return e.code, b"", ""
    except Exception:
        return 0, b"", ""

def check(domain):
    row = {"domain": domain}
    status, body, ctype = get("https://" + domain + "/")
    if status != 200 or b"<" not in body[:2000]:
        # try http fallback once
        status2, body2, ctype2 = get("http://" + domain + "/")
        if status2 == 200:
            status, body, ctype = status2, body2, ctype2
    row["reachable"] = status == 200
    row["status"] = status
    if not row["reachable"]:
        return row
    html = body.decode("utf-8", "ignore")
    low = html.lower()

    row["jsonld"] = ('application/ld+json' in low)
    row["jsonld_org"] = row["jsonld"] and ('"organization"' in low or 'organization' in low)
    m = re.search(r'<meta[^>]+name=["\']description["\'][^>]*content=["\']([^"\']*)', low)
    if not m:
        m = re.search(r'<meta[^>]+content=["\']([^"\']*)["\'][^>]*name=["\']description["\']', low)
    row["meta_desc"] = bool(m and len(m.group(1).strip()) >= 20)
    row["h1_count"] = len(re.findall(r"<h1[\s>]", low))
    row["single_h1"] = row["h1_count"] == 1
    row["canonical"] = 'rel="canonical"' in low or "rel='canonical'" in low
    row["og"] = "og:title" in low
    row["title"] = bool(re.search(r"<title[^>]*>\s*\S", low))

    # robots.txt
    rs, rb, _ = get("https://" + domain + "/robots.txt", 200_000)
    rt = rb.decode("utf-8", "ignore").lower() if rs == 200 else ""
    row["robots"] = rs == 200 and len(rt) > 0
    row["robots_ai"] = any(b in rt for b in AI_BOTS)
    sm = re.search(r"sitemap:\s*(\S+)", rt)
    row["robots_sitemap_line"] = bool(sm)

    # llms.txt
    ls, lb, lct = get("https://" + domain + "/llms.txt", 200_000)
    lt = lb.decode("utf-8", "ignore")
    row["llms_status"] = ls
    row["llms"] = (ls == 200 and len(lt.strip()) >= 40 and "<html" not in lt.lower()[:500])

    # sitemap.xml
    ss, sb, _ = get("https://" + domain + "/sitemap.xml", 300_000)
    st = sb.decode("utf-8", "ignore")[:2000].lower()
    row["sitemap"] = ss == 200 and ("<urlset" in st or "<sitemapindex" in st)
    return row

def main():
    domains = []
    with open("/tmp/opencode/tranco_top.csv") as f:
        for line in f:
            rank, dom = line.strip().split(",")
            if int(rank) <= N:
                domains.append(dom)
    t0 = time.time()
    out = []
    with ThreadPoolExecutor(max_workers=12) as ex:
        for i, row in enumerate(ex.map(check, domains), 1):
            out.append(row)
            if i % 50 == 0:
                print(f"  {i}/{len(domains)} {time.time()-t0:.0f}s", flush=True)
    reach = [r for r in out if r.get("reachable")]
    def pct(key):
        return round(100.0 * sum(1 for r in reach if r.get(key)) / len(reach), 1)
    summary = {
        "sampled": len(out),
        "reachable": len(reach),
        "pct": {k: pct(k) for k in
                ("llms", "robots_ai", "jsonld", "jsonld_org", "meta_desc", "single_h1",
                 "canonical", "og", "sitemap", "robots")},
        "llms_status_counts": {},
        "elapsed_s": round(time.time() - t0, 1),
        "measured_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    for r in reach:
        s = str(r.get("llms_status"))
        summary["llms_status_counts"][s] = summary["llms_status_counts"].get(s, 0) + 1
    summary["llms_domains"] = [r["domain"] for r in reach if r.get("llms")]
    with open("/tmp/opencode/study.json", "w") as f:
        json.dump({"summary": summary, "rows": out}, f, indent=1)
    print(json.dumps(summary, indent=1)[:2000])

main()
