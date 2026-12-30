"""Tests for the playground of the Architecture block."""

import ast
import json
import threading
import urllib.error
import urllib.request

import pytest

from d3blocks.architecture import playground as pg


@pytest.fixture(scope="module")
def server():
    server = pg.Server(seconds=3)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()


def _call(server, path, body=None, **headers):
    data = None if body is None else json.dumps(body).encode()
    headers = {key.replace("_", "-"): value for key, value in headers.items()}
    if body is not None:
        headers.setdefault("X-Playground-Token", server.token)
    request = urllib.request.Request(server.url + path, data=data, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=100) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.read()


def _run(server, code):
    return json.loads(_call(server, "run", {"code": code})[1])


def test_playground_draws_code(server):
    answer = _run(server, "print('hello')\n" + pg.STARTER)
    assert 'id="ar-svg"' in answer["html"]
    assert answer["output"] == "hello\n"
    assert "ethicalads" not in answer["html"]


@pytest.mark.parametrize(
    "code, message, line",
    [
        ("x = 1\nwith Diagram(:", "SyntaxError", 2),
        ("x = 1\n\n1 / 0", "ZeroDivisionError", 3),
        ("import sys\nsys.exit(1)", "SystemExit", 2),
        ("x = 1", "Nothing was drawn", None),
    ],
)
def test_playground_reports_errors(server, code, message, line):
    answer = _run(server, code)
    assert message in answer["error"]
    assert answer["line"] == line


def test_playground_recovers_from_code_that_hangs_or_stops(server):
    assert "took longer" in _run(server, "while True: pass")["error"]
    assert "stopped" in _run(server, "import os; os._exit(1)")["error"]
    assert "html" in _run(server, pg.STARTER)


def test_playground_only_answers_its_own_page(server):
    assert _call(server, "run", {"code": ""}, X_Playground_Token="wrong")[0] == 403
    assert (
        _call(server, "run", {"code": ""}, Host="evil.example:%d" % server.server_port)[
            0
        ]
        == 403
    )
    assert _call(server, "", Host="evil.example:%d" % server.server_port)[0] == 403
    assert server.server_address[0] == "127.0.0.1"
    assert server.token in _call(server, "")[1].decode()
    assert _call(server, "icon/../../x")[0] == 404


def test_playground_examples_draw(server):
    for example in json.loads(_call(server, "examples")[1]):
        if "pip install diagrams" in example["code"] or "aws" in example["code"]:
            pytest.importorskip("diagrams")
        assert "html" in _run(server, example["code"]), example["name"]


def test_playground_blocks(server):
    blocks = {b["name"]: b for b in json.loads(_call(server, "blocks")[1])}
    assert blocks["Service"]["kind"] == "block"
    assert blocks["VPC"]["kind"] == "boundary"
    pytest.importorskip("diagrams")
    assert "programming.framework.FastAPI" in blocks
    assert "programming.framework.Fastapi" not in blocks
    assert _call(server, "icon/aws.compute.EC2")[1].startswith(b"\x89PNG")
    assert _call(server, "icon/aws.compute.Nope")[0] == 404


def test_playground_add_import():
    line = "from d3blocks.architecture.blocks import "
    assert pg.add_import("", "User") == line + "User\n"
    assert pg.add_import(line + "User\nx = 1\n", "aws") == line + "User, aws\nx = 1\n"
    assert pg.add_import(line + "User\n", "User") == line + "User\n"
    assert (
        pg.add_import('"""Doc."""\nimport os\nx = 1\n', "VPC")
        == '"""Doc."""\nimport os\n' + line + "VPC\nx = 1\n"
    )
    assert pg.add_import("with (", "VPC") == line + "VPC\nwith ("
    code = line + "User"
    for name in ("Database", "Service", "LoadBalancer", "Monitoring", "VPC"):
        code = pg.add_import(code, name)
    assert code.startswith(line + "(\n    VPC,\n    Database,\n")
    ast.parse(code)


def test_playground_add_block(server):
    code, line = pg.add_block(pg.STARTER, "Queue", 1)
    assert code.splitlines()[line - 1] == '    queue = Queue("Queue")'
    code, line = pg.add_block(code, "VPC", line)
    code, line = pg.add_block(code, "Worker", line + 1)
    assert code.splitlines()[line - 1] == '        worker = Worker("Worker")'
    code, line = pg.add_block(code, "Worker", line)
    assert code.splitlines()[line - 1] == '        worker_2 = Worker("Worker")'
    assert "pass" not in code
    assert "html" in _run(server, code)
    code, line = pg.add_block(pg.STARTER, "Cache", 5)
    assert code.splitlines()[line - 1] == '        cache = Cache("Cache")'


@pytest.mark.parametrize(
    "header, indent",
    [
        ('with Cloud("P"):  # boundary', 8),
        ('with Cloud("# P"):', 8),
        ('x = Service("P")  # note:', 4),
    ],
)
def test_playground_add_block_below_comment(header, indent):
    code = 'with Diagram("x"):\n    %s\n' % header
    if indent == 8:
        code += '        a = Service("a")\n'
    code, line = pg.add_block(code, "Service", 2)
    added = code.splitlines()[line - 1]
    assert added == " " * indent + 'service = Service("Service")'
    ast.parse(code)


@pytest.mark.parametrize(
    "call",
    [
        'Diagram("é")',
        'Diagram(\n    "é",\n    **options,\n)',
        'd3.architecture(df, positions={"a": [0, 0]}, title="é")',
        'Diagram(\n    "é"  # title\n)',
        'Diagram(\n    "é",  # title, with a comma\n    # and more\n)',
        'Diagram(\n    ("# é")  # title\n)',
        "Diagram(  # nothing yet\n)",
    ],
)
def test_playground_set_positions(call):
    code = "with %s as d:\n    pass\n" % call
    for positions in ({"a": [1, 2.5], 'q"': [3, 4]}, {"b": [5, 6]}):
        code = pg.set_positions(code, positions)
        call = ast.parse(code).body[0].items[0].context_expr
        given = [k.value for k in call.keywords if k.arg == "positions"]
        assert [ast.literal_eval(value) for value in given] == [positions]
    with pytest.raises(ValueError, match="no Diagram"):
        pg.set_positions("x = 1", {})
