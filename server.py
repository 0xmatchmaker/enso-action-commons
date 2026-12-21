"""Run the commons on loopback. No directory serving or public admin endpoint."""

import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import mimetypes
import os
from urllib.parse import parse_qsl, unquote, urlsplit
import zipfile

import commons as c
from connectors.public import refresh


def package():
    base = c.ROOT / "skills" / "enso-watch"
    out = BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(base.rglob("*")):
            if (
                path.is_file()
                and not path.is_symlink()
                and (path.suffix in (".py", ".md", ".json") or path == base / "LICENSE")
            ):
                key = "enso-watch/" + path.relative_to(base).as_posix()
                z.writestr(
                    zipfile.ZipInfo(key),
                    path.read_bytes(),
                    compress_type=zipfile.ZIP_DEFLATED,
                )
    return out.getvalue()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def respond(self, content, status=200, mime="application/json"):
        data = content if isinstance(content, bytes) else c.dump(content).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
        )
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def route(self):
        host = self.headers.get("Host")
        if host not in (
            f"127.0.0.1:{self.server.server_port}",
            f"localhost:{self.server.server_port}",
        ):
            raise PermissionError()
        url = urlsplit(self.path)
        path = unquote(url.path)
        if self.command == "POST":
            if (
                self.headers.get("Origin", "http://" + host) != "http://" + host
                or self.headers.get_content_type() != "application/json"
                or self.headers.get("X-ENSO") != "1"
            ):
                raise PermissionError()
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 48_000:
                raise ValueError("size")
            p = json.loads(self.rfile.read(size))
            if not isinstance(p, dict):
                raise ValueError("body")
            if path == "/api/refresh":
                return self.respond(refresh())
            if path in (
                "/api/submit",
                "/api/mine",
                "/api/pause",
                "/api/withdraw",
                "/api/edit",
            ):
                with c.connection() as db:
                    result = c.story(db, path[5:], p)
                return self.respond(result)
            raise PermissionError()
        if path == "/api/skill":
            return self.respond(
                dict(
                    version=c.VERSION,
                    sha256=hashlib.sha256(package()).hexdigest(),
                    url="/enso-watch-" + c.VERSION + ".zip",
                )
            )
        if path == "/enso-watch-" + c.VERSION + ".zip":
            return self.respond(package(), mime="application/zip")
        if path.startswith("/api/"):
            with c.connection() as db:
                result = c.query(
                    db, path[5:], dict(parse_qsl(url.query, max_num_fields=15))
                )
            return self.respond(result)
        if path in ("/", "/app", "/app/", "/app/en.html"):
            self.send_response(302)
            self.send_header(
                "Location",
                "/app/index.html" + ("?lang=en" if path.endswith("en.html") else ""),
            )
            self.end_headers()
            return
        file = (c.ROOT / path.lstrip("/")).resolve()
        if (
            file.is_relative_to(c.ROOT / "app")
            and file.suffix in (".css", ".js", ".html", ".jpg", ".bin", ".svg")
            and file.is_file()
        ):
            return self.respond(
                file.read_bytes(),
                mime=mimetypes.guess_type(file.name)[0] or "application/octet-stream",
            )
        self.respond({"error": "missing"}, 404)

    def do_GET(self):
        try:
            self.route()
        except PermissionError:
            self.respond({"error": "forbidden"}, 403)
        except (TypeError, ValueError, KeyError, OverflowError):
            self.respond({"error": "invalid request or expired cursor"}, 400)
        except (BrokenPipeError, ConnectionResetError):
            pass

    do_POST = do_HEAD = do_GET


def main():
    os.umask(0o077)
    arg = argparse.ArgumentParser()
    arg.add_argument("--port", type=int, default=8000)
    arg.add_argument("--refresh", action="store_true")
    arg.add_argument("--review", nargs="+", metavar="list|approve|reject")
    opts = arg.parse_args()
    c.init()
    if opts.review:
        with c.connection() as db:
            if opts.review == ["list"]:
                for row in db.execute(
                    "select id,body from stories where state='pending'"
                ):
                    print(row["id"], row["body"])
            elif len(opts.review) == 2 and opts.review[0] in ("approve", "reject"):
                print(
                    c.story(db, opts.review[0], {"id": opts.review[1]}, reviewer=True)
                )
            else:
                arg.error("use --review list or --review approve|reject STORY_ID")
    elif opts.refresh:
        print(refresh(force=True))
    else:
        server = ThreadingHTTPServer(("127.0.0.1", opts.port), Handler)
        print(f"http://127.0.0.1:{server.server_port}/app/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            server.server_close()


if __name__ == "__main__":
    main()
