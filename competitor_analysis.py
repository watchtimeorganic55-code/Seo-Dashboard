from .utils import ask_claude, google_search


def run(keyword: str, domain: str) -> str:
    results = google_search(keyword, num=10)

    if results and "error" not in results[0]:
        listing = "\n".join(
            f"{r['position']}. {r['title']} — {r['link']}" for r in results
        )
        context = f"Real current Google top 10 for '{keyword}':\n{listing}"
    else:
        context = (f"Live Google data unavailable (no SERPAPI_KEY set). "
                   f"Analyze based on general knowledge of what tends to "
                   f"rank for '{keyword}'.")

    prompt = f"""{context}

My site: {domain}

Compare what's currently ranking on Google for "{keyword}" against a
typical page from my site. Identify content gaps, format differences
(list vs guide vs comparison), and 3 concrete things I need to beat them
on Google. Output in markdown."""
    return ask_claude(prompt)
