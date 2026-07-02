from .utils import ask_claude


def run(niche: str, keywords_context: str) -> str:
    prompt = f"""Website niche: {niche}
Keyword research so far:
{keywords_context[:3000]}

Build a 4-week Google SEO content calendar (2 posts/week = 8 posts total).
For each post: title, target keyword, content format (guide/listicle/
comparison/how-to), and why it will rank on Google.

Output a clean markdown table only, no preamble."""
    return ask_claude(prompt)
