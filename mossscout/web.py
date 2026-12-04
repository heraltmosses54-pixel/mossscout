"""Minimal web UI (stdlib http.server). The API key stays server-side.

Layout rule: every panel shares the same column edges — one aligned grid,
symmetric padding, no stray boxes.
"""
from __future__ import annotations

import html
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import agent, memo

_PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MossScout — Solana long-tail due diligence</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin:0; font-family: system-ui, sans-serif; background:#0d1512; color:#e8f2ec; }}
  .wrap {{ max-width: 880px; margin: 0 auto; padding: 32px 20px 48px; }}
  header, .panel {{ width: 100%; }}
  h1 {{ margin: 0 0 4px; font-size: 34px; letter-spacing: .2px; }}
  .sub {{ margin: 0 0 24px; color:#9fc4ae; }}
  .panel {{ background:#14211a; border:1px solid #24402f; border-radius:14px;
            padding:20px; margin:0 0 16px; }}
  form {{ display:flex; gap:10px; flex-wrap:wrap; }}
  input[type=text] {{ flex:1 1 320px; padding:12px 14px; border-radius:10px;
    border:1px solid #2e5240; background:#0d1512; color:#e8f2ec; font-size:16px; }}
  select, button {{ padding:12px 16px; border-radius:10px; font-size:16px; }}
  select {{ background:#0d1512; color:#e8f2ec; border:1px solid #2e5240; }}
  button {{ background:#2f9e63; color:#fff; border:0; cursor:pointer; font-weight:600; }}
  pre {{ white-space:pre-wrap; word-break:break-word; margin:0; line-height:1.55;
         font-family: ui-monospace, monospace; font-size:14px; }}
  .foot {{ color:#9fc4ae; font-size:13px; text-align:center; }}
  a {{ color:#7fd6a4; }}
</style></head><body><div class="wrap">
<header><h1>🌿 MossScout</h1>
<p class="sub">Bilingual (EN / Bahasa Indonesia) due-diligence memos for Solana
long-tail tokens. Every number carries its source. No buy/sell advice.</p></header>
<section class="panel"><form method="get" action="/">
  <input type="text" name="q" placeholder="Token ticker or Solana mint address"
         value="{q}" aria-label="Token ticker or mint address">
  <select name="lang" aria-label="Language">
    <option value="en"{en}>English</option>
    <option value="id"{id}>Bahasa Indonesia</option>
  </select>
  <button type="submit">Scout</button>
</form>
<p class="sub" style="margin:12px 0 0">No key handy?
<a href="/?sample=1&amp;lang={lang}">View the labelled SAMPLE memo</a>.</p></section>
{result}
<p class="foot">Data provided by <a href="https://www.coingecko.com">CoinGecko</a>
and Solana RPC. Diligence only — not financial advice.</p>
</div></body></html>"""


def render_page(query: str = "", lang: str = "en", result_html: str = "") -> str:
    return _PAGE.format(q=html.escape(query, quote=True), lang=lang,
                        en=" selected" if lang == "en" else "",
                        id=" selected" if lang == "id" else "",
                        result=result_html)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep stdout clean; never log keys (none in URLs)
        pass

    def do_GET(self):  # noqa: N802 (http.server API)
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        lang = params.get("lang", ["en"])[0]
        if lang not in ("en", "id"):
            lang = "en"
        if parsed.path == "/api/scout":
            return self._json(params, lang)
        query = params.get("q", [""])[0].strip()
        result = ""
        if params.get("sample"):
            result = self._panel(memo.render(agent.sample_report(), lang))
        elif query:
            result = self._panel(self._live_memo(query, lang))
        self._send(render_page(query, lang, result), "text/html; charset=utf-8")

    def _live_memo(self, query: str, lang: str) -> str:
        if not os.environ.get("COINGECKO_API_KEY"):
            return ("COINGECKO_API_KEY is not set on the server. Copy .env.example "
                    "to .env, add your key, restart — or view the SAMPLE memo.")
        try:
            return memo.render(agent.scout(query), lang)
        except Exception as exc:
            return f"MossScout failed: {exc}"

    @staticmethod
    def _panel(text: str) -> str:
        return f'<section class="panel"><pre>{html.escape(text)}</pre></section>'

    def _json(self, params, lang):
        if params.get("sample"):
            payload = agent.sample_report()
        else:
            query = params.get("q", [""])[0].strip()
            if not query or not os.environ.get("COINGECKO_API_KEY"):
                payload = {"error": "q and server-side COINGECKO_API_KEY required"}
            else:
                try:
                    payload = agent.scout(query)
                except Exception as exc:
                    payload = {"error": str(exc)}
        self._send(json.dumps(payload, default=str), "application/json")

    def _send(self, body: str, content_type: str):
        data = body.encode("utf-8")
        self.send_response(200)
        self.send_header("content-type", content_type)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def serve(port: int = 8000) -> None:
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"MossScout web UI: http://127.0.0.1:{port}  (Ctrl+C to stop)")
    server.serve_forever()
