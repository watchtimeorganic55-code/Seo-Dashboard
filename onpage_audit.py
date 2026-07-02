import requests
from .utils import ask_claude


def run(url: str) -> str:
    fetched_note = ""
    try:
        r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        html_snippet = r.text[:6000]
        fetched_note = f"Live HTML fetched (first 6000 chars):\n{html_snippet}"
    except Exception as e:
        fetched_note = f"Could not fetch the page live ({e}). Give general best-practice guidance instead."

    prompt = f"""URL being audited: {url}

{fetched_note}

Act as a Google on-page SEO auditor. Check for:
- Title tag (present? good length? keyword-optimized?)
- Meta description (present? compelling? right length?)
- H1/H2 structure
- Image alt text usage
- Internal linking signals
- Obvious content thinness or duplication risk

Give a prioritized fix list (Critical / Important / Nice-to-have) in markdown."""
    return ask_claude(prompt)
