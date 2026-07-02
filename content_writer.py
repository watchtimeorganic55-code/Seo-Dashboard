from .utils import ask_claude


def run(target_keyword: str, niche: str) -> str:
    prompt = f"""Write a Google-SEO-optimized blog article targeting the
keyword "{target_keyword}" for a website in the "{niche}" niche.

Requirements:
- Compelling H1
- Clear H2/H3 structure
- 800-1000 words
- Natural keyword usage (no stuffing)
- Ends with a short FAQ section (helps for featured snippets)

Output the article in markdown."""
    return ask_claude(prompt, max_tokens=2500)
