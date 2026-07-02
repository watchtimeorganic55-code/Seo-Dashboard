from .utils import ask_claude


def run(target_site: str, my_site: str, topic: str) -> str:
    prompt = f"""Write a short, non-spammy backlink outreach email.
Target site: {target_site}
My site: {my_site}
Topic/angle to pitch: {topic}

Keep it under 120 words, personal tone, clear ask, no fake flattery."""
    return ask_claude(prompt)
