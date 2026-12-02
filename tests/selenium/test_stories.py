import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def wait(browser, locator):
    return WebDriverWait(browser, 10).until(EC.presence_of_element_located(locator))


def login(browser, base_url):
    browser.get(base_url + "/?login=1")
    wait(browser, (By.NAME, "username")).send_keys("demo")
    browser.find_element(By.NAME, "password").send_keys("clave-prueba")
    browser.find_element(By.CSS_SELECTOR, "form button").click()
    wait(browser, (By.ID, "title"))


def create(browser, title="Preparar entrega", description="Revisar el proyecto"):
    wait(browser, (By.ID, "title")).send_keys(title)
    browser.find_element(By.ID, "description").send_keys(description)
    browser.find_element(By.XPATH, "//button[normalize-space()='Crear tarea']").click()
    wait(browser, (By.PARTIAL_LINK_TEXT, title))


def detail(browser, title="Preparar entrega"):
    wait(browser, (By.PARTIAL_LINK_TEXT, title)).click()
    wait(browser, (By.XPATH, "//h2"))


def post_action(browser, action, task_id, title="Válida", description=""):
    return browser.execute_async_script("""
        const done = arguments[arguments.length - 1];
        const body = new URLSearchParams({
            csrf: document.querySelector('[name=csrf]').value,
            action: arguments[0], id: arguments[1], title: arguments[2], description: arguments[3]
        });
        fetch('/', {method: 'POST', body, redirect: 'follow'})
            .then(r => done(r.status)).catch(e => done('error: ' + e));
    """, action, str(task_id), title, description)


@pytest.mark.parametrize("case", ["valid", "wrong", "empty", "anonymous"])
def test_login(browser, base_url, case):
    if case == "anonymous":
        browser.get(base_url + "/")
        wait(browser, (By.ID, "username"))
        assert "login=1" in browser.current_url
        return
    browser.get(base_url + "/?login=1")
    if case != "empty":
        browser.find_element(By.NAME, "username").send_keys("demo")
        browser.find_element(By.NAME, "password").send_keys(
            "clave-prueba" if case == "valid" else "incorrecta"
        )
    browser.find_element(By.CSS_SELECTOR, "form button").click()
    if case == "valid":
        assert wait(browser, (By.ID, "title")).is_displayed()
    elif case == "wrong":
        assert wait(browser, (By.CSS_SELECTOR, "[role=alert]")).is_displayed()
    else:
        assert not browser.find_element(By.NAME, "username").get_property("validity")["valid"]


@pytest.mark.parametrize("base_url", [("a", "b")], indirect=True)
def test_login_accepts_shortest_required_credentials(browser, base_url):
    browser.get(base_url + "/?login=1")
    browser.find_element(By.NAME, "username").send_keys("a")
    browser.find_element(By.NAME, "password").send_keys("b")
    browser.find_element(By.CSS_SELECTOR, "form button").click()
    assert wait(browser, (By.ID, "title")).is_displayed()


@pytest.mark.parametrize("case", ["described", "optional", "minimum_title", "blank", "spaces"])
def test_create(browser, base_url, case):
    login(browser, base_url)
    if case in ("described", "optional"):
        create(browser, description="Detalle" if case == "described" else "")
        assert "Preparar entrega" in browser.page_source
        return
    if case == "minimum_title":
        create(browser, title="x", description="")
        assert "x" in browser.page_source
        assert len(browser.find_elements(By.CSS_SELECTOR, ".task-list li")) == 1
        return
    field = browser.find_element(By.ID, "title")
    if case == "spaces":
        field.send_keys("   ")
    browser.find_element(By.XPATH, "//button[normalize-space()='Crear tarea']").click()
    if case == "blank":
        assert not field.get_property("validity")["valid"]
    else:
        assert wait(browser, (By.CSS_SELECTOR, "[role=alert]")).is_displayed()
    assert not browser.find_elements(By.CSS_SELECTOR, ".task-list li")


@pytest.mark.parametrize("case", ["existing", "missing", "minimum_id", "below_minimum_id"])
def test_read(browser, base_url, case):
    login(browser, base_url)
    if case == "missing":
        browser.get(base_url + "/?id=999")
        assert "Tarea no encontrada" in browser.page_source
    elif case == "below_minimum_id":
        create(browser)
        browser.get(base_url + "/?id=0")
        assert "Tarea no encontrada" in browser.page_source
        browser.get(base_url + "/")
        assert "Preparar entrega" in browser.page_source
    else:
        create(browser)
        detail(browser)
        assert "Preparar entrega" in browser.page_source
        assert "Revisar el proyecto" in browser.page_source
        if case == "minimum_id":
            assert browser.current_url.endswith("?id=1")


@pytest.mark.parametrize("case", ["valid", "invalid", "missing"])
def test_update(browser, base_url, case):
    login(browser, base_url)
    if case == "missing":
        assert post_action(browser, "update", 999) == 404
        browser.get(base_url + "/?id=999&edit=1")
        assert "Tarea no encontrada" in browser.page_source
        return
    create(browser)
    detail(browser)
    browser.find_element(By.LINK_TEXT, "Editar tarea").click()
    title = wait(browser, (By.ID, "title"))
    title.clear()
    title.send_keys("Actualizada" if case == "valid" else "   ")
    browser.find_element(By.XPATH, "//button[normalize-space()='Guardar cambios']").click()
    if case == "valid":
        assert WebDriverWait(browser, 10).until(
            EC.text_to_be_present_in_element((By.CSS_SELECTOR, ".detail h2"), "Actualizada")
        )
        browser.refresh()
        assert "Actualizada" in browser.page_source
    else:
        assert wait(browser, (By.CSS_SELECTOR, "[role=alert]")).is_displayed()
        browser.get(base_url + "/")
        detail(browser)
        assert "Preparar entrega" in browser.page_source


@pytest.mark.parametrize("case", [
    "title_at_limit", "title_over_limit",
    "description_at_limit", "description_over_limit",
    "id_at_minimum", "id_below_minimum",
])
def test_update_boundaries(browser, base_url, case):
    login(browser, base_url)
    create(browser)
    detail(browser)
    if case == "title_at_limit":
        result = post_action(browser, "update", 1, title="a" * 120, description="Descripción")
        assert result == 200
        browser.get(base_url + "/?id=1")
        assert len(wait(browser, (By.CSS_SELECTOR, ".detail h2")).text) == 120
    elif case == "title_over_limit":
        assert post_action(browser, "update", 1, title="a" * 121) == 422
        browser.get(base_url + "/?id=1")
        assert "Preparar entrega" in browser.page_source
    elif case == "description_at_limit":
        result = post_action(browser, "update", 1, title="Título límite", description="b" * 5000)
        assert result == 200
        browser.get(base_url + "/?id=1")
        assert len(wait(browser, (By.CSS_SELECTOR, ".detail p")).text) == 5000
    elif case == "description_over_limit":
        assert post_action(browser, "update", 1, description="b" * 5001) == 422
        browser.get(base_url + "/?id=1")
        assert "Revisar el proyecto" in browser.page_source
    elif case == "id_at_minimum":
        assert post_action(browser, "update", 1, title="ID mínimo") == 200
        browser.get(base_url + "/?id=1")
        assert "ID mínimo" in browser.page_source
    else:
        assert post_action(browser, "update", 0, title="No debe guardarse") == 404
        browser.get(base_url + "/?id=1")
        assert "Preparar entrega" in browser.page_source


@pytest.mark.parametrize("case", ["cancel", "confirm", "missing"])
def test_delete(browser, base_url, case):
    login(browser, base_url)
    if case == "missing":
        assert post_action(browser, "delete", 999) == 404
        browser.get(base_url + "/?id=999&delete=1")
        assert "Tarea no encontrada" in browser.page_source
        return
    create(browser)
    detail(browser)
    detail_url = browser.current_url
    browser.find_element(By.LINK_TEXT, "Eliminar tarea").click()
    if case == "cancel":
        browser.find_element(By.LINK_TEXT, "Cancelar").click()
        assert "Preparar entrega" in browser.page_source
    else:
        browser.find_element(By.XPATH, "//button[normalize-space()='Eliminar definitivamente']").click()
        wait(browser, (By.ID, "title"))
        assert not browser.find_elements(By.PARTIAL_LINK_TEXT, "Preparar entrega")
        browser.get(detail_url)
        assert "Tarea no encontrada" in browser.page_source


@pytest.mark.parametrize("case", ["minimum_id", "below_minimum_id"])
def test_delete_boundaries(browser, base_url, case):
    login(browser, base_url)
    create(browser)
    detail(browser)
    task_id = 1 if case == "minimum_id" else 0
    expected_status = 200 if case == "minimum_id" else 404
    assert post_action(browser, "delete", task_id) == expected_status
    browser.get(base_url + "/")
    remaining = browser.find_elements(By.PARTIAL_LINK_TEXT, "Preparar entrega")
    assert bool(remaining) is (case == "below_minimum_id")


@pytest.mark.parametrize("case", ["valid", "short_csrf"])
def test_logout(browser, base_url, case):
    login(browser, base_url)
    if case == "short_csrf":
        status = browser.execute_async_script("""
            const done = arguments[arguments.length - 1];
            const token = document.querySelector('[name=csrf]').value.slice(1);
            fetch('/?logout=1', {
                method: 'POST',
                body: new URLSearchParams({csrf: token}),
                redirect: 'manual'
            }).then(response => done(response.status)).catch(error => done(String(error)));
        """)
        assert status == 403
        browser.get(base_url + "/")
        assert wait(browser, (By.ID, "title")).is_displayed()
        return
    browser.find_element(By.XPATH, "//button[normalize-space()='Cerrar sesión']").click()
    wait(browser, (By.ID, "username"))
    browser.get(base_url + "/")
    wait(browser, (By.ID, "username"))
    assert "login=1" in browser.current_url


@pytest.mark.parametrize("case", ["valid", "title_over", "description_over", "html_limits"])
def test_boundaries(browser, base_url, case):
    login(browser, base_url)
    if case == "html_limits":
        title = browser.find_element(By.ID, "title")
        description = browser.find_element(By.ID, "description")
        title.send_keys("a" * 121)
        description.send_keys("b" * 5001)
        assert len(title.get_attribute("value")) == 120
        assert len(description.get_attribute("value")) == 5000
    elif case == "valid":
        create(browser, "é" * 120, "b" * 5000)
        detail(browser, "é" * 120)
        assert "b" * 5000 in browser.page_source
    else:
        result = browser.execute_async_script("""
            const done = arguments[arguments.length - 1];
            const body = new URLSearchParams({
                csrf: document.querySelector('[name=csrf]').value,
                title: arguments[0],
                description: arguments[1]
            });
            fetch('/', {method: 'POST', body, redirect: 'manual'})
                .then(r => done(r.status)).catch(e => done('error: ' + e));
        """, "a" * (121 if case == "title_over" else 1),
             "b" * (5001 if case == "description_over" else 0))
        assert result == 422
        browser.get(base_url + "/")
        assert not browser.find_elements(By.CSS_SELECTOR, ".task-list li")
