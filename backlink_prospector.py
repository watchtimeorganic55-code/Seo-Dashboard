from .utils import ask_claude, google_search


def run(niche: str) -> str:
    query = f'"{niche}" "write for us" OR "guest post" OR "resources"'
    results = google_search(query, num=10)

    if results and "error" not in results[0]:
        listing = "\n".join(f"- {r['title']} — {r['link']}" for r in results)
        context = f"Real Google results for potential backlink targets:\n{listing}"
    else:
        context = "Live Google data unavailable (no SERPAPI_KEY set). Suggest generic outreach targets based on the niche."

    prompt = f"""Niche: {niche}
{context}

List 10 realistic backlink opportunities (guest post sites, resource
pages, directories relevant to this niche) that would help Google
rankings. For each: site type, why it's relevant, and outreach angle.
Output as a markdown table."""
    return ask_claude(prompt)
