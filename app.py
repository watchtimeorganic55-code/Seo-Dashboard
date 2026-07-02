"""
SERP Command — multi-website Google SEO agent dashboard.

Run locally:
    pip install -r requirements.txt
    export ANTHROPIC_API_KEY=sk-ant-...
    export SERPAPI_KEY=...          (optional, enables real rank checks)
    python app.py

Deploy: see README.md
"""
import os
import sqlite3
from datetime import datetime, timezone

from flask import Flask, jsonify, request, render_template, g

from agents import AGENTS, MODULES

DB_PATH = os.environ.get("DB_PATH", "seo_dashboard.db")

app = Flask(__name__)


# ---------- DB ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            url TEXT NOT NULL,
            niche TEXT,
            keywords TEXT,
            created_at TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            site_id INTEGER NOT NULL,
            agent TEXT NOT NULL,
            status TEXT,
            result TEXT,
            created_at TEXT,
            FOREIGN KEY(site_id) REFERENCES sites(id)
        )
    """)
    conn.commit()
    conn.close()


def now():
    return datetime.now(timezone.utc).isoformat()


# ---------- Pages ----------
@app.route("/")
def index():
    return render_template("index.html", agents=AGENTS)


# ---------- Sites API ----------
@app.route("/api/sites", methods=["GET"])
def list_sites():
    db = get_db()
    sites = db.execute("SELECT * FROM sites ORDER BY id DESC").fetchall()
    out = []
    for s in sites:
        run_count = db.execute(
            "SELECT COUNT(*) c FROM runs WHERE site_id=?", (s["id"],)
        ).fetchone()["c"]
        last_run = db.execute(
            "SELECT created_at FROM runs WHERE site_id=? ORDER BY id DESC LIMIT 1",
            (s["id"],),
        ).fetchone()
        out.append({
            "id": s["id"],
            "name": s["name"],
            "url": s["url"],
            "niche": s["niche"],
            "keywords": (s["keywords"] or "").split(",") if s["keywords"] else [],
            "created_at": s["created_at"],
            "run_count": run_count,
            "last_run": last_run["created_at"] if last_run else None,
        })
    return jsonify(out)


@app.route("/api/sites", methods=["POST"])
def add_site():
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    url = (data.get("url") or "").strip()
    niche = (data.get("niche") or "").strip()
    keywords = (data.get("keywords") or "").strip()

    if not name or not url:
        return jsonify({"error": "name and url are required"}), 400
    if not url.startswith("http"):
        url = "https://" + url

    db = get_db()
    cur = db.execute(
        "INSERT INTO sites (name, url, niche, keywords, created_at) VALUES (?,?,?,?,?)",
        (name, url, niche, keywords, now()),
    )
    db.commit()
    return jsonify({"id": cur.lastrowid}), 201


@app.route("/api/sites/<int:site_id>", methods=["DELETE"])
def delete_site(site_id):
    db = get_db()
    db.execute("DELETE FROM runs WHERE site_id=?", (site_id,))
    db.execute("DELETE FROM sites WHERE id=?", (site_id,))
    db.commit()
    return jsonify({"ok": True})


@app.route("/api/sites/<int:site_id>", methods=["GET"])
def get_site(site_id):
    db = get_db()
    s = db.execute("SELECT * FROM sites WHERE id=?", (site_id,)).fetchone()
    if not s:
        return jsonify({"error": "not found"}), 404

    latest = {}
    for agent_key in AGENTS:
        row = db.execute(
            "SELECT * FROM runs WHERE site_id=? AND agent=? ORDER BY id DESC LIMIT 1",
            (site_id, agent_key),
        ).fetchone()
        if row:
            latest[agent_key] = {
                "status": row["status"],
                "result": row["result"],
                "created_at": row["created_at"],
            }

    return jsonify({
        "id": s["id"],
        "name": s["name"],
        "url": s["url"],
        "niche": s["niche"],
        "keywords": (s["keywords"] or "").split(",") if s["keywords"] else [],
        "runs": latest,
    })


# ---------- Agent execution ----------
def dispatch_agent(agent_key, site_row, db):
    name = site_row["name"]
    url = site_row["url"]
    niche = site_row["niche"] or name
    keywords = [k.strip() for k in (site_row["keywords"] or "").split(",") if k.strip()]
    primary_kw = keywords[0] if keywords else niche

    if agent_key == "keyword_research":
        return MODULES[agent_key].run(niche, keywords)

    if agent_key == "content_strategy":
        prior = db.execute(
            "SELECT result FROM runs WHERE site_id=? AND agent='keyword_research' ORDER BY id DESC LIMIT 1",
            (site_row["id"],),
        ).fetchone()
        context = prior["result"] if prior else ""
        return MODULES[agent_key].run(niche, context)

    if agent_key == "onpage_audit":
        return MODULES[agent_key].run(url)

    if agent_key == "meta_optimizer":
        return MODULES[agent_key].run(f"Homepage of {name}", primary_kw)

    if agent_key == "content_writer":
        return MODULES[agent_key].run(primary_kw, niche)

    if agent_key == "technical_seo":
        return MODULES[agent_key].run(url)

    if agent_key == "competitor_analysis":
        return MODULES[agent_key].run(primary_kw, url)

    if agent_key == "backlink_prospector":
        return MODULES[agent_key].run(niche)

    if agent_key == "outreach_email":
        return MODULES[agent_key].run("TargetSite.com", name, primary_kw)

    if agent_key == "rank_tracker":
        return MODULES[agent_key].run(keywords, url)

    raise ValueError(f"Unknown agent {agent_key}")


@app.route("/api/sites/<int:site_id>/run/<agent_key>", methods=["POST"])
def run_agent(site_id, agent_key):
    if agent_key not in AGENTS:
        return jsonify({"error": "unknown agent"}), 400

    db = get_db()
    site_row = db.execute("SELECT * FROM sites WHERE id=?", (site_id,)).fetchone()
    if not site_row:
        return jsonify({"error": "site not found"}), 404

    try:
        result = dispatch_agent(agent_key, site_row, db)
        status = "done"
    except Exception as e:
        result = f"Agent failed: {e}"
        status = "error"

    db.execute(
        "INSERT INTO runs (site_id, agent, status, result, created_at) VALUES (?,?,?,?,?)",
        (site_id, agent_key, status, result, now()),
    )
    db.commit()

    return jsonify({"status": status, "result": result, "created_at": now()})


@app.route("/api/agents", methods=["GET"])
def get_agents():
    return jsonify(AGENTS)


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("DEBUG", "0") == "1")
else:
    # also init when imported by a WSGI server (gunicorn on Render/Railway)
    init_db()
