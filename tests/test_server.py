"""The two local servers must behave identically and refuse what they should refuse.  FILTRATION_PWSH=path/to/pwsh adds the PowerShell server."""
import json, os, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request, http.client, pytest
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); pwsh = os.environ.get("FILTRATION_PWSH") or shutil.which("pwsh") or shutil.which("powershell")
@pytest.fixture(scope="module", params=["python"] + (["powershell"] if pwsh else []))
def srv(request, tmp_path_factory):
    d = str(tmp_path_factory.mktemp("f")); port = 8811 if request.param == "python" else 8831
    for x in ("server", "serve.py"): (shutil.copytree if os.path.isdir(os.path.join(root, x)) else shutil.copy)(os.path.join(root, x), os.path.join(d, x))
    os.makedirs(d + "/app/vendor"); shutil.copy(root + "/app/index.html", d + "/app"); open(d + "/app/x.wasm", "wb").write(bytes(range(256)) * 40); open(d + "/secret.txt", "w").write("secret")
    cmd = [sys.executable, d + "/serve.py", str(port), "--no-browser"] if request.param == "python" else [pwsh, "-NoProfile", "-File", d + "/server/server.ps1", "-Port", str(port), "-NoBrowser"]
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, env={**os.environ, "DOTNET_SYSTEM_GLOBALIZATION_INVARIANT": "1"})
    for _ in range(80):
        try: urllib.request.urlopen(f"http://localhost:{port}/api/info", timeout=1); break
        except Exception: time.sleep(.25)
    yield port, d; p.terminate()
def call(port, path, method="GET", body=None, headers=None, host=None):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=10); c.putrequest(method, path, skip_host=True); c.putheader("Host", host or f"localhost:{port}")
    for k, v in (headers or {}).items(): c.putheader(k, v)
    if body is not None: c.putheader("Content-Length", str(len(body)))
    c.endheaders(body); r = c.getresponse(); b = r.read(); return r.status, r.getheader("Content-Type"), b
H = {"X-Filtration": "1"}
def test_info(srv): s, t, b = call(srv[0], "/api/info"); j = json.loads(b); assert s == 200 and j["app"] == "filtration" and j["store"] and j["folder"]
def test_index_and_types(srv): assert call(srv[0], "/")[1].startswith("text/html"); s, t, b = call(srv[0], "/x.wasm"); assert t == "application/wasm" and b == bytes(range(256)) * 40
def test_missing(srv): assert call(srv[0], "/nothing.js")[0] == 404
@pytest.mark.parametrize("p", ["/../secret.txt", "/%2e%2e/secret.txt", "/..%2fsecret.txt", "/..%5csecret.txt"])
def test_no_escape_from_app_folder(srv, p): s, _, b = call(srv[0], p); assert b"secret" not in b and s >= 400
def test_round_trip(srv):
    doc = json.dumps({"t": 1, "v": "Itô ∫ σ dW \" \\ नमस्ते"}, ensure_ascii=False).encode(); assert call(srv[0], "/api/doc/note-abc_1", "PUT", doc, H)[0] == 200
    assert json.loads(call(srv[0], "/api/docs")[2])["note-abc_1"] == json.loads(doc); d2 = b'{"t":2,"v":null}'; call(srv[0], "/api/doc/note-abc_1", "PUT", d2, H); assert json.loads(call(srv[0], "/api/docs")[2])["note-abc_1"]["t"] == 2
def test_large_document(srv): d = json.dumps({"t": 1, "v": "x" * 3_000_000}).encode(); assert call(srv[0], "/api/doc/big", "PUT", d, H)[0] == 200; assert len(json.loads(call(srv[0], "/api/docs")[2])["big"]["v"]) == 3_000_000
def test_refuses_without_header(srv): assert call(srv[0], "/api/doc/evil", "PUT", b'{"t":1}')[0] == 400; assert not os.path.exists(srv[1] + "/userdata/docs/evil.json")
def test_refuses_bad_names(srv): assert call(srv[0], "/api/doc/..%2f..%2fevil", "PUT", b'{"t":1}', H)[0] >= 400; assert not os.path.exists(srv[1] + "/evil.json")
def test_refuses_other_hosts(srv): assert call(srv[0], "/api/docs", host="evil.example")[0] in (400, 403, 404)
def test_refuses_other_methods(srv): assert call(srv[0], "/index.html", "DELETE")[0] >= 400


def test_an_unread_download_does_not_block_others(srv):
    import socket
    port, d = srv; open(d + "/app/big.wasm", "wb").write(os.urandom(1 << 20) * 24); held = []
    for _ in range(2):
        s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4096); s.connect(("127.0.0.1", port)); s.sendall(f"GET /big.wasm HTTP/1.1\r\nHost: localhost:{port}\r\n\r\n".encode()); held.append(s)
    time.sleep(1); t = time.time(); assert call(port, "/api/info")[0] == 200 and time.time() - t < 3
    [s.close() for s in held]; r = call(port, "/big.wasm"); assert r[0] == 200 and r[2] == open(d + "/app/big.wasm", "rb").read()
