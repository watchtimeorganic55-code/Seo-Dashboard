from .utils import ask_claude


def run(niche: str, seed_keywords: list) -> str:
    prompt = f"""Website niche: {niche}
Seed keywords: {', '.join(seed_keywords) if seed_keywords else 'none given, infer from niche'}

Act as a Google SEO keyword researcher. Generate 30 keyword ideas a real
person searches on Google for this niche. For each keyword give:
- keyword
- search intent (informational / commercial / transactional / navigational)
- estimated difficulty to rank #1 on Google (Low/Medium/High)
- one-line content angle to target it

Output a clean markdown table only, no preamble."""
    return ask_claude(prompt)
