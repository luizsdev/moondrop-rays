#!/bin/zsh
set -eu
cd "$(dirname "$0")"
exec python3 -B - <<'PY'
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
import hashlib,subprocess,secrets,time
page=Path("Install.html").read_bytes()
if hashlib.sha256(page).hexdigest()!="@@SHA@@":
 raise SystemExit("Installer integrity check failed. Stop here.")
route="/"+secrets.token_hex(16)
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path!=route or self.headers.get("Host")!=host:
   self.send_error(404);return
  self.send_response(200)
  self.send_header("Content-Type","text/html; charset=utf-8")
  self.send_header("Cache-Control","no-store")
  self.send_header("Content-Length",str(len(page)))
  self.end_headers()
  self.wfile.write(page)
  self.server.done=True
 def log_message(self,*args):pass
with HTTPServer(("127.0.0.1",0),Handler) as server:
 host="127.0.0.1:"+str(server.server_port)
 server.timeout=1
 server.done=False
 print("Opening Chrome. Keep the cable connected and do not reload during the update.")
 subprocess.run(["/usr/bin/open","-a","Google Chrome","http://"+host+route],check=True)
 end=time.monotonic()+90
 while not server.done and time.monotonic()<end:server.handle_request()
PY
