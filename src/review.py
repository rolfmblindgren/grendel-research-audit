"""Local, source-verified candidate review. Does not estimate diagnostic accuracy."""
import argparse
import csv
import hashlib
import html
import json
import secrets
import sqlite3
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from src.audit import digest, get_article, metadata, parse_xml, text_of

SOURCES = (("text", "checks.csv"), ("table", "tables/table_checks.csv"),
           ("descriptive", "tables/granularity_candidates.csv"))
DECISIONS = {"consistent", "inconsistent", "not_checkable", "extraction_error", "duplicate"}
DESCRIPTIVE = {"eligible_for_granularity_review", "not_checkable", "extraction_error", "duplicate"}

def stable_id(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def load_candidates(directory, xml=None):
    raw = (xml or directory / "source.xml").read_bytes()
    sha = digest(raw)
    root = parse_xml(raw)
    meta = metadata(get_article(root))
    def anchor(path):
        nodes = root.xpath(path)
        if len(nodes) != 1 or not hasattr(nodes[0], "itertext"):
            raise ValueError(f"unresolved source anchor: {path}")
        return text_of(nodes[0])
    candidates = {}
    for kind, filename in SOURCES:
        path = directory / filename
        if not path.exists():
            continue
        with path.open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                if row["article_sha256"] != sha:
                    raise ValueError("source hash mismatch")
                evidence = {}
                for key in ("source_anchor", "stat_anchor", "p_anchor", "df_anchors",
                            "sd_anchor", "n_anchor", "scale_anchor", "row_anchor", "table_anchor"):
                    if row.get(key):
                        for item in row[key].split(";"):
                            if item:
                                evidence[item] = anchor(item)
                if kind == "text":
                    source = evidence[row["source_anchor"]]
                    if digest(source.encode()) != row["segment_sha256"]:
                        raise ValueError("segment hash mismatch")
                    start, end = int(row["offset_start"]), int(row["offset_end"])
                    if not 0 <= start < end <= len(source) or source[start:end] != row["raw"]:
                        raise ValueError("reported excerpt does not match source")
                # Exact duplicate records collapse; distinct anchors remain independent candidates.
                cid = stable_id([kind, row])
                candidates[cid] = {"id": cid, "kind": kind, "row": row,
                                   "evidence": evidence, "article": meta}
    return candidates

def open_log(path):
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS reviews (
      seq INTEGER PRIMARY KEY, candidate_id TEXT NOT NULL, reviewer TEXT NOT NULL,
      decision TEXT NOT NULL, rationale TEXT NOT NULL, utc TEXT NOT NULL,
      UNIQUE(candidate_id, reviewer))""")
    return db

def bind_manifest(db, candidates):
    fingerprint = stable_id(sorted(candidates))
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS manifest (fingerprint TEXT NOT NULL)")
        existing=db.execute("SELECT fingerprint FROM manifest").fetchall()
        if not existing:
            if db.execute("SELECT 1 FROM reviews LIMIT 1").fetchone():
                raise ValueError("existing reviews lack manifest binding")
            db.execute("INSERT INTO manifest VALUES(?)",(fingerprint,))
        elif existing != [(fingerprint,)]:
            raise ValueError("review database belongs to a different candidate manifest")
    return fingerprint

def record(db, candidates, cid, reviewer, decision, rationale):
    if cid not in candidates:
        raise ValueError("unknown candidate")
    reviewer, rationale = reviewer.strip(), rationale.strip()
    allowed = DESCRIPTIVE if candidates[cid]["kind"] == "descriptive" else DECISIONS
    if not reviewer or not rationale or len(reviewer) > 100 or len(rationale) > 4000 or decision not in allowed:
        raise ValueError("reviewer, valid decision and rationale required")
    with db:
        db.execute("INSERT INTO reviews(candidate_id,reviewer,decision,rationale,utc) VALUES(?,?,?,?,?)",
                   (cid, reviewer, decision, rationale, datetime.now(timezone.utc).isoformat()))

def export_log(db):
    return [dict(zip(("seq","candidate_id","reviewer","decision","rationale","utc"), r))
            for r in db.execute("SELECT * FROM reviews ORDER BY seq")]

def e(value):
    return html.escape(str(value), quote=True)

STYLE = """
*{box-sizing:border-box}body{font:16px system-ui;color:#172b31;background:#f2f5f4;margin:0}
header{background:#173c3b;color:white;padding:24px max(24px,calc((100vw - 1120px)/2))}
header h1{margin:0;font-size:25px}header p{margin:5px 0}main{max-width:1120px;margin:24px auto;padding:0 20px}
a{color:#075e59}section{background:white;border:1px solid #d6e0dc;border-radius:10px;padding:20px;margin:14px 0}
h2,h3{margin-top:0}label{display:block;font-weight:600;margin:14px 0 5px}input,select,textarea{font:inherit;width:100%;padding:10px;border:1px solid #a9bcb7;border-radius:5px}
button{background:#185d54;color:white;border:0;border-radius:5px;padding:11px 17px;font:inherit;cursor:pointer;margin-top:12px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f3f6f5;padding:12px}
small{color:#536962}li{padding:6px 0} .warning{border-left:4px solid #c19031}table{width:100%;border-collapse:collapse}td,th{padding:8px;text-align:left;border-bottom:1px solid #d6e0dc}
"""
def page(title, body):
    return f'<!doctype html><html lang="nb"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{e(title)}</title><style>{STYLE}</style><header><h1>Grendel · forskningsrevisjon</h1><p>Lokalt vurderingsverktøy</p></header><main>{body}</main></html>'

def render_index(candidates, reviews):
    counts = {}
    for r in reviews:
        counts[r["candidate_id"]] = counts.get(r["candidate_id"], 0) + 1
    rows = "".join(f'<tr><td><a href="/candidate/{cid}">{e(c["article"]["title"])}</a></td><td>{e(c["kind"])}</td><td>{counts.get(cid,0)}</td></tr>' for cid,c in candidates.items())
    return page("Kandidater", f'<section><h2>{len(candidates)} kandidater</h2><p>{len(counts)} har minst én vurdering. Kandidater er ikke bekreftede feil. Automatisk resultat er skjult før egen vurdering.</p><p><a href="/export">Eksporter vurderinger (JSON)</a></p></section><section><table><thead><tr><th>Artikkel</th><th>Kildetype</th><th>Vurderinger</th></tr></thead><tbody>{rows}</tbody></table></section>')

def render_candidate(c, token, reveal=False):
    evidence = "".join(f'<details open><summary>{e(a)}</summary><pre>{e(t)}</pre></details>' for a,t in c["evidence"].items())
    row = c["row"]
    fields = ["test","df1","df2","reported_stat","comparison","reported_p"] if c["kind"] != "descriptive" else ["mean","sd","n","column_header","candidate_kind"]
    values = "".join(f'<tr><th>{e(k)}</th><td>{e(row.get(k,""))}</td></tr>' for k in fields)
    options = DESCRIPTIVE if c["kind"] == "descriptive" else DECISIONS
    select = "".join(f'<option value="{e(s)}">{e(s)}</option>' for s in sorted(options))
    automated = ""
    if reveal:
        automated = '<section class="warning"><h2>Automatisk resultat</h2><p>Referanseberegning, ikke fasit. Andre vurderere bør ikke lese dette før selvstendig vurdering.</p><pre>'+e(json.dumps(row,ensure_ascii=False,indent=2))+'</pre></section>'
    return page("Vurder kandidat", f'<a href="/">← Kandidatliste</a><section><h2>{e(c["article"]["title"])}</h2><small>{e(c["id"])}</small><h3>Kildeankere og utdrag</h3>{evidence}</section><section><h2>Rapportert statistikk</h2><table>{values}</table><p>Kontroller effektive n, skala, frihetsgrader, sidedness, justering og avrunding. En uklar forutsetning er ikke en feil.</p></section><section><h2>Selvstendig vurdering</h2><form method="post" action="/candidate/{c["id"]}"><input type="hidden" name="token" value="{e(token)}"><label for="reviewer">Vurderer-ID</label><input id="reviewer" name="reviewer" required maxlength="100"><label for="decision">Beslutning</label><select id="decision" name="decision" required><option value="">Velg</option>{select}</select><label for="rationale">Begrunnelse og beregning</label><textarea id="rationale" name="rationale" rows="5" required maxlength="4000"></textarea><button>Lagre vurdering</button></form></section>{automated}')

def serve(candidates, db, port):
    token = secrets.token_urlsafe(32)
    # Single-user, loopback only. Not suitable for internet exposure.
    class Handler(BaseHTTPRequestHandler):
        def send(self, content, status=200, mime="text/html; charset=utf-8", download=False):
            raw = content.encode()
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'")
            if download:
                self.send_header("Content-Disposition", 'attachment; filename="reviews.json"')
            self.end_headers()
            self.wfile.write(raw)
        def valid_host(self):
            return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"
        def do_GET(self):
            if not self.valid_host():
                self.send("Invalid host",403); return
            url = urlsplit(self.path)
            if url.path == "/":
                self.send(render_index(candidates,export_log(db)));return
            if url.path == "/export":
                self.send(json.dumps({"manifest_sha256":stable_id(sorted(candidates)),"reviews":export_log(db)},ensure_ascii=False,indent=2),mime="application/json",download=True);return
            cid = url.path.removeprefix("/candidate/")
            if url.path.startswith("/candidate/") and cid in candidates:
                # This is a solo local tool: reveal is available only after at least one logged assessment.
                reveal = url.query == "reveal=1" and bool(db.execute("SELECT 1 FROM reviews WHERE candidate_id=?",(cid,)).fetchone())
                self.send(render_candidate(candidates[cid],token,reveal));return
            self.send("Not found",404)
        def do_POST(self):
            if not self.valid_host() or self.headers.get("Origin") not in (None,f"http://127.0.0.1:{self.server.server_port}"):
                self.send("Invalid origin",403);return
            try:
                n = int(self.headers.get("Content-Length","0"))
                if not 0 < n <= 32000: raise ValueError("invalid body size")
                d = parse_qs(self.rfile.read(n).decode(),strict_parsing=True)
                if not secrets.compare_digest(d["token"][0],token): raise ValueError("invalid form token")
                cid = urlsplit(self.path).path.removeprefix("/candidate/")
                record(db,candidates,cid,d["reviewer"][0],d["decision"][0],d["rationale"][0])
                self.send_response(303)
                self.send_header("Location",f"/candidate/{cid}?reveal=1")
                self.end_headers()
            except (ValueError,KeyError,sqlite3.IntegrityError) as err:
                self.send(page("Vurdering ikke lagret",f'<p>{e(err)}</p><a href="/">Tilbake</a>'),400)
    with HTTPServer(("127.0.0.1",port),Handler) as server:
        print(f"http://127.0.0.1:{server.server_port}",flush=True)
        server.serve_forever()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directories",type=Path,nargs="+")
    p.add_argument("--db",type=Path,required=True)
    p.add_argument("--xml",type=Path,help="Override source XML for one directory (fixture)")
    p.add_argument("--port",type=int,default=8765)
    args=p.parse_args()
    if args.xml and len(args.directories)!=1:p.error("--xml requires one directory")
    candidates={}
    for d in args.directories:candidates.update(load_candidates(d,args.xml))
    args.db.parent.mkdir(parents=True,exist_ok=True)
    with open_log(args.db) as db:
        bind_manifest(db,candidates)
        serve(candidates,db,args.port)
if __name__=="__main__":main()
