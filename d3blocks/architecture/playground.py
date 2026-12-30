"""Playground: write architecture diagrams as code and see them while typing.

>>> python -m d3blocks.architecture.playground

The page runs the Python code that is typed in it. The server therefore only
listens on this computer, and only answers the page it served itself. The code
runs in a separate process that is restarted when it takes too long.

Library     : d3blocks
Github      : https://github.com/d3blocks/d3blocks
License     : GPL3
"""

import argparse
import ast
import contextlib
import io
import json
import keyword
import os
import pkgutil
import queue
import re
import secrets
import subprocess
import sys
import threading
import tokenize
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .icons import BOUNDARIES, CATEGORIES, ICONS
from .vendor import vendor_blocks, vendor_icon, vendor_module

BLOCKS_MODULE = "d3blocks.architecture.blocks"
CODE_NAME = "<diagram>"
RUN_SECONDS = 15
START_SECONDS = 90
MAX_BODY = 2_000_000

STARTER = """from d3blocks.architecture.blocks import Cloud, Database, Diagram, Edge, Service, User

with Diagram("My architecture", dark_mode="auto"):
    user = User("Customer")
    with Cloud("Production"):
        api = Service("API", tech="Python")
        db = Database("Orders", tech="SQL")
    user >> Edge("Place order", protocol="HTTPS", step=1) >> api
    api >> Edge("Store", kind="data", step=2) >> db
"""


# %% Running code (in the worker process)
def run_code(code):
    """Run diagram code; returns {'html', 'output'} or {'error', 'line', 'output'}."""
    from ..d3blocks import D3Blocks

    pages, original = [], D3Blocks.show

    def show(self, **kwargs):
        # Draw into the playground instead of a file or a new browser tab.
        self.config.update({"showfig": False, "filepath": None, "support": None})
        self.config["notebook"] = False
        html = original(self, **{**kwargs, "showfig": False, "filepath": None})
        pages.append(html)
        return html

    output, argv = io.StringIO(), sys.argv
    D3Blocks.show, sys.argv = show, ["playground"]
    try:
        with contextlib.redirect_stdout(output):
            exec(compile(code, CODE_NAME, "exec"), {"__name__": "__main__"})
    except BaseException as error:  # SystemExit and KeyboardInterrupt as well
        line = (
            getattr(error, "lineno", None) if isinstance(error, SyntaxError) else None
        )
        for frame in traceback.extract_tb(error.__traceback__):
            if frame.filename == CODE_NAME:
                line = frame.lineno
        message = error.msg if isinstance(error, SyntaxError) else str(error)
        return {
            "error": "%s: %s" % (type(error).__name__, message),
            "line": line,
            "output": output.getvalue(),
        }
    finally:
        D3Blocks.show, sys.argv = original, argv
    if not pages:
        return {
            "error": 'Nothing was drawn. Start with: with Diagram("Title"):',
            "line": None,
            "output": output.getvalue(),
        }
    return {"html": pages[-1], "output": output.getvalue()}


def _worker():
    """Read code as JSON lines and answer with JSON lines."""
    answers = os.fdopen(os.dup(sys.stdout.fileno()), "w", encoding="utf-8")
    sys.stdout = io.StringIO()
    from .. import d3blocks  # noqa: F401  (loaded before the first diagram)

    print(json.dumps({"ready": True}), file=answers, flush=True)
    for request in io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8"):
        print(json.dumps(run_code(json.loads(request))), file=answers, flush=True)


class Runner:
    """Runs code in a worker process, which is replaced when it hangs or stops."""

    def __init__(self, seconds=RUN_SECONDS):
        self.seconds = seconds
        self._lock = threading.Lock()
        self._process = None

    def start(self):
        with self._lock:
            self._start()

    def _start(self):
        if self._process is not None and self._process.poll() is None:
            return
        self._process = subprocess.Popen(
            [sys.executable, "-m", __spec__.name if __spec__ else __name__, "--worker"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            encoding="utf-8",
        )
        self._answers = queue.Queue()
        threading.Thread(
            target=self._read, args=(self._process, self._answers), daemon=True
        ).start()
        if self._next(START_SECONDS) is None:
            self._kill()
            raise RuntimeError("The Python process of the playground did not start.")

    @staticmethod
    def _read(process, answers):
        for line in process.stdout:
            answers.put(line)
        answers.put(None)

    def _next(self, seconds):
        try:
            line = self._answers.get(timeout=seconds)
        except queue.Empty:
            return None
        return None if line is None else json.loads(line)

    def _kill(self):
        if self._process is not None:
            self._process.kill()
            self._process.wait()
            self._process = None

    def run(self, code):
        with self._lock:
            try:
                self._start()
                self._process.stdin.write(json.dumps(code) + "\n")
                self._process.stdin.flush()
            except (OSError, RuntimeError) as error:
                self._kill()
                return {"error": str(error), "line": None, "output": ""}
            answer = self._next(self.seconds)
            if answer is None:
                self._kill()
                message = (
                    "The code stopped, or took longer than %d seconds." % self.seconds
                )
                return {"error": message, "line": None, "output": ""}
            return answer

    def close(self):
        with self._lock:
            self._kill()


# %% Editing code
def _offsets(code):
    """Function from (line, utf-8 column) of the ast module to an index in the text."""
    lines = code.splitlines(keepends=True)
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line))

    def index(line, column):
        return starts[line - 1] + len(
            lines[line - 1].encode("utf-8")[:column].decode("utf-8")
        )

    return index


def _code_end(code):
    """Index after the last character of `code` that is not a comment or white space.

    Works for code that stops halfway, such as a single line or an open bracket.
    """
    starts, end = [0], 0
    for line in code.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    try:
        for token in tokenize.generate_tokens(io.StringIO(code).readline):
            if token.type != tokenize.COMMENT and token.string.strip():
                end = starts[token.end[0] - 1] + token.end[1]
    except (tokenize.TokenError, SyntaxError):
        pass  # The code stops halfway; the tokens before that count.
    return end


def add_import(code, name):
    """Import `name` from the blocks module, extending an import that is already there."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        # Not parseable while typing: a separate import at the top is always valid.
        if re.search(
            r"^from %s import .*\b%s\b" % (re.escape(BLOCKS_MODULE), name), code, re.M
        ):
            return code
        return "from %s import %s\n%s" % (BLOCKS_MODULE, name, code)
    index = _offsets(code)
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == BLOCKS_MODULE:
            names = {
                a.name if a.asname is None else "%s as %s" % (a.name, a.asname)
                for a in node.names
            }
            if name in names or "*" in names:
                return code
            # Order of ruff and isort: CONSTANTS, Classes, functions.
            names = sorted(
                names | {name},
                key=lambda n: (not (n.isupper() and len(n) > 1), n[0].islower(), n),
            )
            line = "from %s import %s" % (BLOCKS_MODULE, ", ".join(names))
            if len(line) > 88:
                line = "from %s import (\n    %s,\n)" % (
                    BLOCKS_MODULE,
                    ",\n    ".join(names),
                )
            start, end = (
                index(node.lineno, node.col_offset),
                index(node.end_lineno, node.end_col_offset),
            )
            return code[:start] + line + code[end:]
    line = "from %s import %s\n" % (BLOCKS_MODULE, name)
    imports = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    after = (
        imports[-1]
        if imports
        else tree.body[0]
        if ast.get_docstring(tree) is not None
        else None
    )
    if after is None:
        return line + ("\n" if code.strip() else "") + code
    end = index(after.end_lineno, after.end_col_offset)
    return code[:end] + "\n" + line.rstrip("\n") + code[end:]


def add_block(code, block, line):
    """Import a block and use it below `line` (1-based). Returns (code, line of the new block).

    `block` is a name such as 'Service', 'VPC' or 'aws.compute.EC2'.
    """
    lines = code.splitlines()
    last = max((i for i, text in enumerate(lines, 1) if text.strip()), default=0)
    line = min(max(line, 1), last) if last else 0
    # Outside the diagram (such as in the imports): add it at the end.
    if line and not re.match(r"\s+\S|with\b", lines[line - 1]):
        line = last
    before = lines[line - 1] if line else ""
    indent = re.match(r"\s*", before).group()
    header = before.strip()
    if header[: _code_end(header)].endswith(":"):
        indent += "    "

    name = block.rpartition(".")[2]
    boundaries = {b["name"] for b in builtin_catalog() if b["kind"] == "boundary"}
    if block in boundaries:
        new = ['%swith %s("%s"):' % (indent, block, name), indent + "    pass"]
    else:
        variable = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", name).lower()
        used = set(re.findall(r"\w+", code)) | set(keyword.kwlist)
        base, i = variable, 1
        while variable in used:
            i += 1
            variable = "%s_%d" % (base, i)
        new = ['%s%s = %s("%s")' % (indent, variable, block, name)]
    if before.strip() == "pass":
        lines[line - 1 : line] = new
        position = line
    else:
        lines[line:line] = new
        position = line + 1
    changed = "\n".join(lines) + "\n"
    imported = add_import(changed, block.partition(".")[0])
    return imported, position + imported.count("\n") - changed.count("\n")


def set_positions(code, positions):
    """Write `positions` into the last Diagram(...) or architecture(...) call of the code."""
    tree, index = ast.parse(code), _offsets(code)
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and getattr(node.func, "id", getattr(node.func, "attr", None))
        in ("Diagram", "architecture")
    ]
    if not calls:
        raise ValueError("The code has no Diagram(...) to add the positions to.")
    call = max(calls, key=lambda node: node.lineno)
    indent = " " * (
        len(code.splitlines()[call.lineno - 1])
        - len(code.splitlines()[call.lineno - 1].lstrip())
    )
    rows = [
        "%s    %s: %s,\n" % (indent + "    ", json.dumps(k, ensure_ascii=False), v)
        for k, v in positions.items()
    ]
    value = "{\n%s%s    }" % ("".join(rows), indent)
    for argument in call.keywords:
        if argument.arg == "positions":
            start = index(argument.value.lineno, argument.value.col_offset)
            end = index(argument.value.end_lineno, argument.value.end_col_offset)
            changed = code[:start] + value + code[end:]
            break
    else:
        end = index(call.end_lineno, call.end_col_offset) - 1
        body = code[:end].rstrip()
        if call.lineno == call.end_lineno and (call.args or call.keywords):
            # One argument group per line, as ruff would write it.
            start = (
                code.index("(", index(call.func.end_lineno, call.func.end_col_offset))
                + 1
            )
            body = "%s\n%s    %s" % (code[:start], indent, body[start:].strip())
        # The comma goes before a comment that follows the last argument.
        last = _code_end(body)
        comma = "" if body[:last].endswith((",", "(")) else ","
        changed = "%s%s%s\n%s    positions=%s,\n%s%s" % (
            body[:last],
            comma,
            body[last:],
            indent,
            value,
            indent,
            code[end:],
        )
    ast.parse(changed)
    return changed


# %% Blocks and examples
def builtin_catalog():
    """Bundled blocks and boundaries for the block list."""
    from . import blocks

    out = []
    for name, cls in vars(blocks).items():
        if not isinstance(cls, type) or cls in (blocks.Block, blocks.Boundary):
            continue
        if issubclass(cls, blocks.Block):
            category, glyph = ICONS[cls.icon]
            out.append(
                {
                    "name": name,
                    "kind": "block",
                    "group": "Built-in",
                    "glyph": glyph,
                    "color": CATEGORIES[category],
                }
            )
        elif issubclass(cls, blocks.Boundary):
            style = BOUNDARIES[cls.type]
            out.append(
                {
                    "name": name,
                    "kind": "boundary",
                    "group": "Boundaries",
                    "glyph": style["glyph"],
                    "color": style["color"],
                }
            )
    return out


def vendor_catalog():
    """All blocks of the diagrams package; empty when it is not installed."""
    from .blocks import VENDORS

    out = []
    for vendor in VENDORS:
        try:
            package = vendor_module(vendor)
        except ImportError:
            continue
        for module in pkgutil.iter_modules(package.__path__):
            path = "%s.%s" % (vendor, module.name)
            # Several names can refer to one block (Fastapi, FastAPI): the last is the preferred spelling.
            names = {cls: name for name, cls in vendor_blocks(path).items()}
            out += [
                {"name": "%s.%s" % (path, name), "kind": "vendor", "group": vendor}
                for name in names.values()
            ]
    return out


def load_examples():
    """Example scripts of a source checkout, without their command line handling."""
    out = [{"name": "Starter", "code": STARTER}]
    for path in sorted(
        (Path(__file__).parents[2] / "examples").glob("architecture_*.py")
    ):
        code = path.read_text(encoding="utf-8")
        short = re.sub(r"^output = .*sys\.argv.*\n+", "", code, flags=re.M)
        short = re.sub(r"^ *\*\*output,\n", "", short, flags=re.M)
        short = re.sub(r"^    support=None,\n", "", short, flags=re.M)
        short = re.sub(r'\A""".*?"""\n+', "", short, flags=re.S)
        if "sys." not in short:
            code = re.sub(r"^import sys\n+", "", short, flags=re.M)
        name = path.stem.replace("architecture_", "").replace("_", " ")
        out.append(
            {
                "name": {
                    "aws": "AWS",
                    "rag": "RAG",
                    "openstack": "OpenStack",
                    "onprem": "On-prem",
                }.get(name, name.capitalize()),
                "code": code,
            }
        )
    return out


# %% Server
class Server(ThreadingHTTPServer):
    daemon_threads = True
    # On Windows, reuse would allow a second playground on the same port.
    allow_reuse_address = False

    def __init__(self, port=0, seconds=RUN_SECONDS):
        super().__init__(("127.0.0.1", port), Handler)
        self.token = secrets.token_urlsafe(24)
        self.runner = Runner(seconds)
        self._catalog, self._catalog_lock = None, threading.Lock()

    @property
    def url(self):
        return "http://127.0.0.1:%d/" % self.server_port

    def catalog(self):
        with self._catalog_lock:
            if self._catalog is None:
                self._catalog = builtin_catalog() + vendor_catalog()
            return self._catalog

    def server_close(self):
        self.runner.close()
        super().server_close()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, body, kind="application/json", status=200, cache=False):
        body = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header(
            "Content-Type",
            kind + ("" if kind.startswith("image/") else "; charset=utf-8"),
        )
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "max-age=86400" if cache else "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
            "img-src 'self' data: blob:; connect-src 'self'; frame-src 'self' blob:",
        )
        self.end_headers()
        self.wfile.write(body)

    def _allowed_host(self):
        # Another site can point its own name at 127.0.0.1; such requests carry that name.
        return self.headers.get("Host") in (
            "%s:%d" % (h, self.server.server_port) for h in ("127.0.0.1", "localhost")
        )

    def do_GET(self):
        if not self._allowed_host():
            return self._send({"error": "Unknown host."}, status=403)
        if self.path == "/":
            page = (Path(__file__).parent / "d3js" / "playground.html").read_text(
                encoding="utf-8"
            )
            return self._send(
                page.replace("__TOKEN__", self.server.token).encode("utf-8"),
                "text/html",
            )
        if self.path == "/blocks":
            return self._send(self.server.catalog())
        if self.path == "/examples":
            return self._send(load_examples())
        icon = re.fullmatch(r"/icon/(\w+\.\w+\.\w+)", self.path)
        if icon:
            try:
                path = vendor_icon(icon.group(1))
            except ValueError:
                return self._send({"error": "Unknown icon."}, status=404)
            return self._send(
                path.read_bytes(),
                "image/" + path.suffix[1:].replace("jpg", "jpeg"),
                cache=True,
            )
        return self._send({"error": "Not found."}, status=404)

    def do_POST(self):
        token = self.headers.get("X-Playground-Token", "")
        if not self._allowed_host() or not secrets.compare_digest(
            token.encode(), self.server.token.encode()
        ):
            return self._send(
                {"error": "Reload the page: this playground was restarted."}, status=403
            )
        size = int(self.headers.get("Content-Length") or 0)
        if size > MAX_BODY:
            return self._send({"error": "The code is too long."}, status=413)
        try:
            request = json.loads(self.rfile.read(size))
            if self.path == "/run":
                return self._send(self.server.runner.run(str(request["code"])))
            if self.path == "/add":
                code, line = add_block(
                    str(request["code"]), str(request["block"]), int(request["line"])
                )
                return self._send({"code": code, "line": line})
            if self.path == "/positions":
                return self._send(
                    {
                        "code": set_positions(
                            str(request["code"]), dict(request["positions"])
                        )
                    }
                )
        except (KeyError, TypeError, ValueError, SyntaxError) as error:
            return self._send({"error": "%s" % error}, status=400)
        return self._send({"error": "Not found."}, status=404)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="python -m d3blocks.architecture.playground",
        description="Write architecture diagrams as code and see them while typing.",
    )
    parser.add_argument(
        "--port", type=int, default=8765, help="port on this computer (default: 8765)"
    )
    parser.add_argument(
        "--no-browser", action="store_true", help="do not open the browser"
    )
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    options = parser.parse_args(argv)
    if options.worker:
        return _worker()
    try:
        server = Server(options.port)
    except OSError:
        server = Server(0)
        print("Port %d is in use, so another one is used." % options.port)
    # Load Python and the block list while the browser opens.
    threading.Thread(target=server.runner.start, daemon=True).start()
    threading.Thread(target=server.catalog, daemon=True).start()
    print("Playground: %s  (stop with Ctrl+C)" % server.url, flush=True)
    if not options.no_browser:
        webbrowser.open(server.url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
