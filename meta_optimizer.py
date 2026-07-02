from .utils import ask_claude


def run(page_description: str, target_keyword: str) -> str:
    prompt = f"""Page: {page_description}
Target Google keyword: {target_keyword}

Write 5 title tag options (under 60 characters) and 5 meta description
options (under 155 characters) optimized to rank AND get clicks on Google.
Include the keyword naturally in each. Output as a markdown table."""
    return ask_claude(prompt)
