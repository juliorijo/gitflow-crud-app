import hashlib
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import time
import urllib.error
import urllib.request

import pytest
import pytest_html
from selenium import webdriver


ROOT = Path(__file__).resolve().parents[2]


def capture_screenshot(driver, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not driver.save_screenshot(str(path)) or not path.is_file():
        raise RuntimeError("No se pudo guardar la captura")
    return path


def php_command():
    php = shutil.which("php")
    if php is None:
        raise RuntimeError("PHP no está disponible en PATH")
    extension_dir = Path(php).resolve().parent / "ext"
    args = [php]
    if (extension_dir / "php_pdo_sqlite.dll").is_file():
        args += ["-d", f"extension_dir={extension_dir}", "-d", "extension=pdo_sqlite"]
    return args


@pytest.fixture
def base_url(request, tmp_path):
    username, password = getattr(request, "param", ("demo", "clave-prueba"))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    command = php_command()
    hashed = subprocess.run(
        command + ["-r", "echo password_hash($argv[1], PASSWORD_DEFAULT);", password],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    env = os.environ.copy()
    env.update(TASK_LOGIN_USER=username, TASK_LOGIN_PASSWORD_HASH=hashed,
               TASK_DB_PATH=str(tmp_path / "tasks.sqlite"))
    log_path = tmp_path / "server.log"
    with log_path.open("w+", encoding="utf-8") as log:
        server = subprocess.Popen(
            command + ["-S", f"127.0.0.1:{port}", "-t", str(ROOT / "public")],
            cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
        )
        try:
            deadline = time.monotonic() + 10
            while True:
                try:
                    with urllib.request.urlopen(base + "/?login=1", timeout=1) as response:
                        if response.status == 200:
                            break
                except (OSError, urllib.error.URLError):
                    if server.poll() is not None or time.monotonic() >= deadline:
                        log.flush()
                        raise RuntimeError(f"El servidor PHP no inició: {log_path.read_text(encoding='utf-8')}")
                    time.sleep(0.1)
            yield base
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()


@pytest.fixture
def browser(request, base_url):
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,900")
    driver = webdriver.Chrome(options=options)
    request.node._scenario_driver = driver
    try:
        yield driver
    finally:
        driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if "browser" not in item.fixturenames:
        return
    if report.when != "call" and not (report.when == "setup" and report.failed):
        return
    extra = getattr(report, "extras", [])
    driver = getattr(item, "_scenario_driver", None)
    if driver is None:
        extra.append(pytest_html.extras.text("Captura no disponible: el navegador no inició."))
    else:
        html_path = Path(item.config.getoption("htmlpath") or "reports/report.html")
        name = re.sub(r"[^a-zA-Z0-9_-]+", "-", item.name).strip("-")
        digest = hashlib.sha256(item.nodeid.encode()).hexdigest()[:10]
        path = html_path.parent / "screenshots" / f"{name}-{digest}.png"
        try:
            capture_screenshot(driver, path)
            extra.append(pytest_html.extras.url(f"screenshots/{path.name}", name="Captura"))
        except Exception as exc:
            original_failure = str(report.longrepr) if report.failed else ""
            report.outcome = "failed"
            capture_error = f"No se pudo guardar la captura: {exc}"
            report.longrepr = f"{original_failure}\n{capture_error}".strip()
            extra.append(pytest_html.extras.text(capture_error))
    report.extras = extra
