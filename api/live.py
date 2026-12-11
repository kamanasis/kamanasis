"""Vercel function: draws Commit City from your current GitHub data each time it is requested.
Needs two environment variables in Vercel: GH_TOKEN (a GitHub token) and GH_USER."""
import os, sys, traceback
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import city  # the same drawing code the workflow uses

ERROR_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="860" height="80"><rect width="860" height="80" '
             'rx="14" fill="#0d1117"/><text x="430" y="46" text-anchor="middle" fill="#8b949e" '
             'font-family="monospace">Commit City could not reach GitHub. Try again shortly.</text></svg>')


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            os.environ.setdefault("GH_USER", "kamanasis")
            body, cache = city.draw(city.fetch(), False), "public, max-age=60, s-maxage=60"
        except (Exception, SystemExit):
            traceback.print_exc()                    # details go to Vercel's logs only
            body, cache = ERROR_SVG, "no-store"
        data = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
        self.send_header("Cache-Control", cache)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
