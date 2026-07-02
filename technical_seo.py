import requests
from .utils import ask_claude


def run(url: str) -> str:
    checks = {}
    base = url.rstrip("/")

    for path, name in [("/robots.txt", "robots.txt"), ("/sitemap.xml", "sitemap.xml")]:
        try:
            r = requests.get(base + path, timeout=8, headers={"User-Agent": "Mozilla/5.0"})
            checks[name] = f"Status {r.status_code}, {len(r.text)} bytes"
        except Exception as e:
            checks[name] = f"Could not fetch ({e})"

    https_ok = url.startswith("https://")

    try:
        r2 = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        load_note = f"Homepage responded {r2.status_code} in {r2.elapsed.total_seconds():.2f}s"
    except Exception as e:
        load_note = f"Homepage fetch failed ({e})"

    raw_report = f"""HTTPS: {'Yes' if https_ok else 'No — this hurts Google rankings'}
robots.txt: {checks.get('robots.txt')}
sitemap.xml: {checks.get('sitemap.xml')}
Load check: {load_note}"""

    prompt = f"""Technical SEO scan results for {url}:
{raw_report}

Act as a technical SEO specialist. Explain what these results mean for
Google rankings and give a prioritized action list (Critical/Important/
Nice-to-have) in markdown."""
    return ask_claude(prompt)
