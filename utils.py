"""
Shared helpers used by every agent:
- ask_claude(): calls Anthropic API to do the "thinking" work
  (keyword ideas, content, audits, emails, etc.)
- google_search(): calls SerpAPI to get REAL Google results
  (used for rank tracking, competitor analysis, backlink prospecting)
"""
import os
import requests
import anthropic

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
SERPAPI_KEY = os.environ.get("SERPAPI_KEY", "")

_client = None


def _get_client():
    global _client
    if _client is None:
        if not ANTHROPIC_API_KEY:
            raise RuntimeError(
                "ANTHROPIC_API_KEY missing. Set it as an environment variable."
            )
        _client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    return _client


def ask_claude(prompt: str, system: str = "You are a senior SEO strategist.",
                max_tokens: int = 1500) -> str:
    client = _get_client()
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    parts = [b.text for b in response.content if b.type == "text"]
    return "\n".join(parts).strip()


def google_search(query: str, num: int = 10) -> list:
    """Returns a list of {position, title, link, snippet} from real Google
    results via SerpAPI. Requires SERPAPI_KEY. Returns [] if key missing
    or request fails, so callers must handle the empty case gracefully."""
    if not SERPAPI_KEY:
        return []
    try:
        resp = requests.get(
            "https://serpapi.com/search.json",
            params={
                "engine": "google",
                "q": query,
                "num": num,
                "api_key": SERPAPI_KEY,
            },
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        results = []
        for item in data.get("organic_results", []):
            results.append({
                "position": item.get("position"),
                "title": item.get("title"),
                "link": item.get("link"),
                "snippet": item.get("snippet"),
            })
        return results
    except Exception as e:
        return [{"error": str(e)}]


def find_domain_position(query: str, domain: str) -> dict:
    """Finds where `domain` ranks on Google for `query`."""
    results = google_search(query, num=20)
    if not results:
        return {"query": query, "position": None, "note": "SERPAPI_KEY not set or search failed"}
    for r in results:
        link = (r.get("link") or "")
        if domain.replace("https://", "").replace("http://", "").rstrip("/") in link:
            return {"query": query, "position": r["position"], "url": link}
    return {"query": query, "position": None, "note": "Not found in top 20"}
