from . import (
    keyword_research,
    content_strategy,
    onpage_audit,
    meta_optimizer,
    content_writer,
    technical_seo,
    competitor_analysis,
    backlink_prospector,
    outreach_email,
    rank_tracker,
)

AGENTS = {
    "keyword_research": {
        "label": "Keyword Research",
        "desc": "Google keyword ideas + intent + difficulty",
    },
    "content_strategy": {
        "label": "Content Strategy",
        "desc": "4-week SEO content calendar",
    },
    "onpage_audit": {
        "label": "On-Page Audit",
        "desc": "Title/meta/headings check + fixes",
    },
    "meta_optimizer": {
        "label": "Meta Optimizer",
        "desc": "Title tag & meta description variants",
    },
    "content_writer": {
        "label": "Content Writer",
        "desc": "Full SEO blog article",
    },
    "technical_seo": {
        "label": "Technical SEO",
        "desc": "robots.txt, sitemap, HTTPS, speed",
    },
    "competitor_analysis": {
        "label": "Competitor Analysis",
        "desc": "Real Google SERP comparison",
    },
    "backlink_prospector": {
        "label": "Backlink Prospector",
        "desc": "Real backlink opportunities from Google",
    },
    "outreach_email": {
        "label": "Outreach Email",
        "desc": "Backlink request email draft",
    },
    "rank_tracker": {
        "label": "Rank Tracker",
        "desc": "Live Google position per keyword",
    },
}

MODULES = {
    "keyword_research": keyword_research,
    "content_strategy": content_strategy,
    "onpage_audit": onpage_audit,
    "meta_optimizer": meta_optimizer,
    "content_writer": content_writer,
    "technical_seo": technical_seo,
    "competitor_analysis": competitor_analysis,
    "backlink_prospector": backlink_prospector,
    "outreach_email": outreach_email,
    "rank_tracker": rank_tracker,
}
