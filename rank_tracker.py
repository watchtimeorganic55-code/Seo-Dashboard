from .utils import find_domain_position


def run(keywords: list, domain: str) -> str:
    if not keywords:
        return "No keywords configured for this site yet."

    lines = ["| Keyword | Google Position |", "|---|---|"]
    for kw in keywords[:15]:
        result = find_domain_position(kw, domain)
        pos = result.get("position")
        if pos:
            lines.append(f"| {kw} | #{pos} |")
        else:
            note = result.get("note", "Not found in top 20")
            lines.append(f"| {kw} | {note} |")
    return "\n".join(lines)
