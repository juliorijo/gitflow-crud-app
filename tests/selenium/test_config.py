import http.cookiejar
import os
from pathlib import Path
import re
import socket
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

import pytest

from conftest import ROOT, php_command


@pytest.mark.parametrize("case", ["missing", "invalid_hash", "bad_database"])
def test_invalid_configuration_is_explicit(tmp_path, case):
    command = php_command()
    hashed = subprocess.run(
        command + ["-r", "echo password_hash('clave-prueba', PASSWORD_DEFAULT);"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    env = os.environ.copy()
    env.pop("TASK_LOGIN_USER", None)
    env.pop("TASK_LOGIN_PASSWORD_HASH", None)
    env["TASK_DB_PATH"] = str(tmp_path / "missing" / "tasks.sqlite")
    if case != "missing":
        env["TASK_LOGIN_USER"] = "demo"
        env["TASK_LOGIN_PASSWORD_HASH"] = "not-a-hash" if case == "invalid_hash" else hashed
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}/?login=1"
    server = subprocess.Popen(
        command + ["-S", f"127.0.0.1:{port}", "-t", str(ROOT / "public")],
        cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    try:
        deadline = time.monotonic() + 10
        while True:
            try:
                response = opener.open(url, timeout=1)
                break
            except urllib.error.HTTPError as error:
                response = error
                break
            except urllib.error.URLError:
                if server.poll() is not None or time.monotonic() >= deadline:
                    raise RuntimeError("El servidor de configuración no inició")
                time.sleep(0.1)
        body = response.read().decode("utf-8")
        if case in ("missing", "invalid_hash"):
            assert response.status == 503
            assert "not-a-hash" not in body
        else:
            assert response.status == 200
            token = re.search(r'name="csrf" value="([^"]+)"', body).group(1)
            data = urllib.parse.urlencode(
                {"csrf": token, "username": "demo", "password": "clave-prueba"}
            ).encode()
            with pytest.raises(urllib.error.HTTPError) as error:
                opener.open(url, data=data)
            assert error.value.code == 500
            assert not (tmp_path / "missing" / "tasks.sqlite").exists()
    finally:
        server.terminate()
        server.wait(timeout=5)
