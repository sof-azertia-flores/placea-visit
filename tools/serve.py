"""Small fixed-port private web preview. Precompressed Godot files are optional."""

from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlsplit
import pathlib


class Files(SimpleHTTPRequestHandler):
    def send_head(self):
        if "gzip" in self.headers.get("Accept-Encoding", ""):
            src = pathlib.Path(self.translate_path(urlsplit(self.path).path))
            gz = pathlib.Path(str(src) + ".gz")
            if src.is_file() and gz.is_file() and gz.stat().st_mtime >= src.stat().st_mtime:
                self.send_response(200)
                self.send_header("Content-Type", self.guess_type(str(src)))
                self.send_header("Content-Encoding", "gzip")
                self.send_header("Content-Length", str(gz.stat().st_size))
                self.send_header("Vary", "Accept-Encoding")
                self.end_headers()
                return gz.open("rb")
        return super().send_head()

    def list_directory(self, path):
        self.send_error(404)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 3000), Files).serve_forever()
