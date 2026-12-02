from pathlib import Path

import pytest

from conftest import capture_screenshot

pytest_plugins = ["pytester"]


class FailedCapture:
    def save_screenshot(self, path):
        return False


def test_screenshot_failure_is_not_success(tmp_path):
    with pytest.raises(RuntimeError, match="captura"):
        capture_screenshot(FailedCapture(), tmp_path / "scenario.png")


class SuccessfulCapture:
    def save_screenshot(self, path):
        Path(path).write_bytes(b"png")
        return True


def test_screenshot_success_creates_file(tmp_path):
    path = tmp_path / "scenario.png"
    assert capture_screenshot(SuccessfulCapture(), path) == path
    assert path.is_file()


@pytest.mark.parametrize("case", ["assertion", "capture", "startup"])
def test_failed_scenario_report_includes_evidence_or_error(pytester, case):
    plugin = Path(__file__).with_name("conftest.py").read_text(encoding="utf-8")
    pytester.makeconftest(plugin + f'''
@pytest.fixture
def browser(request):
    if {case!r} == "startup":
        raise RuntimeError("navegador no disponible")
    class Driver:
        def save_screenshot(self, path):
            if {case!r} == "capture":
                return False
            Path(path).write_bytes(b"png")
            return True
    driver = Driver()
    request.node._scenario_driver = driver
    yield driver
''')
    pytester.makepyfile('def test_scenario(browser):\n    assert False, "fallo deliberado"\n')
    result = pytester.runpytest_subprocess("-q", "--html=report.html", "--self-contained-html")
    assert result.ret != 0
    report = pytester.path.joinpath("report.html").read_text(encoding="utf-8")
    assert "test_scenario" in report
    images = list(pytester.path.joinpath("screenshots").glob("*.png"))
    if case == "assertion":
        assert len(images) == 1
        assert images[0].name in report
    else:
        assert not images
        assert ("captura" if case == "capture" else "navegador") in report.lower()
        if case == "capture":
            assert "fallo deliberado" in report
