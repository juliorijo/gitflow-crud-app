# Selenium Assignment Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Completar el CRUD local de tareas con autenticación y entregar historias y evidencia reproducible de pruebas Selenium.

**Architecture:** Extender `public/index.php` y `TaskStore` existentes, protegiendo el CRUD con una sesión PHP y aislando la base de datos de cada prueba. Un conjunto pytest controla un servidor PHP y un navegador por escenario, guarda capturas y genera un informe HTML; las historias y la demostración se publican en las plataformas autorizadas cuando exista acceso.

**Tech Stack:** PHP 8.2+, PDO SQLite, iconv, Python 3.10+, pytest 8, Selenium 4, pytest-html 4, Chrome/Chromium y ChromeDriver compatibles.

**Spec:** `docs/superpowers/specs/2026-12-02-selenium-assignment-design.md`

## Global Constraints

- Conservar CRUD, validación, escape, protección CSRF y pruebas PHP existentes.
- Aplicación para uso local: sin despliegue público, registro, recuperación de contraseñas ni gestión multiusuario.
- Título obligatorio: máximo 120 caracteres; descripción opcional: máximo 5000 caracteres.
- Credenciales de prueba configuradas fuera del código versionado; contraseña almacenada como hash.
- No borrar ni modificar la base de datos personal `var/tasks.sqlite` durante las pruebas.
- Al menos cinco historias con criterios de aceptación y rechazo; Selenium cubre inicio de sesión y CRUD con casos positivos, negativos y de límites.
- Cada escenario intenta guardar una captura, incluso si falla; informe HTML identifica escenario, resultado y evidencia o error explícito.
- Tablero en Jira o Azure DevOps; video público en YouTube o OneDrive. No usar Google Drive ni Selenium IDE.
- No publicar ni afirmar que se publicó un entregable externo sin acceso, autorización y verificación real.
- Los commits propuestos son pasos de ejecución posteriores a la revisión del plan, no acciones de esta fase.

## Review Focus

1. Configuración de credenciales ausente o hash inválido: no permitir acceso y mostrar un error explícito sin divulgar el hash. **Prueba:** tarea 1, `test_login_configuration`.
2. Sesión cerrada o acceso anónimo mediante POST directo: no modificar tareas. **Prueba:** tarea 1, `test_protected_requests`.
3. SQLite de prueba inaccesible o ruta personal inadvertida: fallar explícitamente y preservar datos personales. **Prueba:** tarea 2, `test_database_isolation`.
4. Navegador o captura no disponible: registrar el fallo, nunca informar éxito ni inventar imagen. **Prueba:** tarea 3, `test_evidence_failures`.
5. Datos UTF-8 y límites de HTML frente al servidor: contar caracteres y no guardar valores excesivos aunque se evite `maxlength`. **Prueba:** tarea 4, `test_boundaries`.

---

## Mapa de archivos

| Archivo | Responsabilidad |
|---|---|
| `public/index.php` | Rutas y formularios de login/logout, control de sesión y CRUD existente. |
| `src/Auth.php` | Validar configuración local y credenciales, sin almacenamiento de contraseñas en texto claro. |
| `src/TaskStore.php` | Persistencia y validaciones existentes; conservar su interfaz. |
| `tests/http.php` | Pruebas HTTP existentes y de autenticación con servidor aislado. |
| `tests/tasks.php` | Pruebas existentes de `TaskStore`. |
| `tests/requirements.txt` | Dependencias Python de Selenium y reporte. |
| `tests/selenium/conftest.py` | Servidor, navegador, aislamiento por escenario y captura/reporte. |
| `tests/selenium/test_evidence.py` | Pruebas de fallos de infraestructura y evidencia. |
| `tests/selenium/test_stories.py` | Escenarios de las seis historias y límites. |
| `docs/selenium-stories.md` | Historias, criterios y matriz de trazabilidad. |
| `README.md` | Configuración local, ejecución y ubicación de evidencias. |
| `.gitignore` | Ignorar dependencias locales, base de datos y reportes generados. |

### Task 1: Autenticación y protección del CRUD

**Files:**
- Create: `src/Auth.php`
- Modify: `public/index.php`, `tests/http.php`
- Test: `tests/http.php`, `tests/tasks.php`

**Interfaces:**
- Consumes: `TASK_LOGIN_USER` y `TASK_LOGIN_PASSWORD_HASH` del entorno del servidor; sesiones PHP y el token CSRF existente.
- Produces: `final class Auth` con `__construct(string $username, string $passwordHash)` y `verify(string $username, string $password): bool`; `GET /?login=1`, `POST /?login=1` con `username`, `password`, `csrf`, y `POST /?logout=1` con `csrf`. El constructor rechaza configuración vacía o hash no reconocido.
- Las respuestas de login incorrecto son HTTP 401; acceso anónimo a CRUD redirige con 303 a `/?login=1`; logout válido redirige con 303 a login; CSRF incorrecto responde 403. Configuración inválida responde 503 sin revelar secretos.

- [ ] **Step 1: Escribir pruebas HTTP fallidas.** En `tests/http.php` conservar `request()` y `verify()`, crear `test_login_configuration()` y `test_protected_requests()`; usar servidores temporales y una contraseña de prueba `clave-prueba` hasheada con `password_hash()`. Comprobar: configuración ausente/hash inválido devuelve 503 sin incluir el hash; GET y POST anónimos al CRUD redirigen y no crean tareas; credenciales vacías/incorrectas devuelven 401; login válido redirige y cambia la cookie de sesión; POST sin CSRF devuelve 403; logout con CSRF invalida la sesión y el siguiente GET protegido redirige. Adaptar los casos CRUD existentes para iniciar sesión, volver a extraer el token CSRF tras el login y copiar `src/Auth.php` al servidor temporal.

```php
[$status] = request('/', ['action' => 'create', 'title' => 'No guardar']);
verify($status === 303, 'Anonymous POST is redirected');
[$status, $page] = request('/?login=1', ['username' => 'demo', 'password' => 'incorrecta', 'csrf' => $token]);
verify($status === 401, 'Invalid credentials are rejected');
```

- [ ] **Step 2: Comprobar fallo.** Ejecutar `php tests\http.php`; esperar fallo porque el login y el bloqueo anónimo todavía no existen.
- [ ] **Step 3: Implementar.** Añadir `Auth` usando `password_get_info`, `password_verify` y comparación segura del nombre. En `public/index.php`, validar configuración antes de permitir acceso, procesar login/logout con CSRF, regenerar ID de sesión al autenticar y destruir sesión/cookie al salir; proteger tanto GET como POST antes de inicializar `TaskStore`. Mantener mensajes sin secretos y el resto del CRUD.
- [ ] **Step 4: Comprobar regresiones.** Ejecutar `php -l src\Auth.php; php -l public\index.php; php tests\tasks.php; php tests\http.php`. Esperar ambas pruebas terminadas correctamente y sintaxis válida.
- [ ] **Step 5: Commit.** `git add src\Auth.php public\index.php tests\http.php docs\superpowers\specs\2026-12-02-selenium-assignment-design.md docs\superpowers\plans\2026-12-02-selenium-assignment.md; git commit -m "feat: protect tasks with local login" -m "Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>"`

### Task 2: Aislamiento de SQLite

**Files:**
- Modify: `public/index.php`, `tests/http.php`
- Test: `tests/http.php`, `tests/tasks.php`

**Interfaces:**
- Consumes: `TASK_DB_PATH` opcional en el entorno del servidor.
- Produces: la ruta SQLite configurada por `TASK_DB_PATH`; si no se define, conservar `var/tasks.sqlite`. `TaskStore::__construct(PDO $db)` y sus métodos públicos no cambian.

- [ ] **Step 1: Escribir `test_database_isolation()`.** En `tests/http.php`, arrancar un servidor con `TASK_DB_PATH` apuntando a un directorio temporal propio; crear una tarea autenticada y verificar que aparece solo en esa base. Repetir con una ruta bajo un directorio inexistente o no escribible: esperar respuesta de error y ninguna creación en `var/tasks.sqlite`. Registrar el estado previo de la base personal sin modificarla.

```php
verify(is_file($testDatabase), 'Test database was created at the configured path');
verify($personalBefore === $personalAfter, 'Personal database was not changed');
verify($badPathStatus >= 500, 'Unusable test database reports an error');
```

- [ ] **Step 2: Comprobar fallo.** Ejecutar `php tests\http.php`; esperar fallo porque todavía no se respeta `TASK_DB_PATH`.
- [ ] **Step 3: Implementar.** Resolver la ruta configurada y abrir SQLite con PDO; crear `var` solo para la ruta predeterminada. Ante errores de ruta o apertura, responder con error explícito, sin recurrir silenciosamente a la base personal. Mantener el aislamiento de las copias temporales que ya utiliza `tests/http.php`.
- [ ] **Step 4: Comprobar.** Ejecutar `php tests\tasks.php; php tests\http.php`; esperar `Task tests passed` y `HTTP tests passed`.
- [ ] **Step 5: Commit.** `git add public\index.php tests\http.php; git commit -m "feat: isolate task database for tests" -m "Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>"`

### Task 3: Ejecución Selenium y evidencia

**Files:**
- Create: `tests/requirements.txt`, `tests/selenium/conftest.py`, `tests/selenium/test_evidence.py`
- Modify: `.gitignore`
- Test: `tests/selenium/test_evidence.py`

**Interfaces:**
- Produces: fixtures pytest `base_url: str` y `browser: selenium.webdriver.Chrome`; `browser` depende de `base_url`. Cada escenario usa servidor PHP, directorio SQLite y navegador propios; `base_url` usa `127.0.0.1` y puerto libre. La cuenta temporal es `demo`/`clave-prueba`, hasheada mediante PHP al arrancar.
- Produces: `capture_screenshot(driver, path: pathlib.Path) -> pathlib.Path`, que lanza excepción si falla o si Selenium devuelve `False`; `reports/report.html` y `reports/screenshots/<id-de-escenario>.png`. El ID debe ser único también para parámetros.

- [ ] **Step 1: Escribir `test_evidence_failures`.** En `tests/selenium/test_evidence.py`, definir el fixture `failing_driver` con `save_screenshot()` que devuelve `False` y probar con drivers simulados que `capture_screenshot` devuelve la ruta solo si crea imagen y devuelve éxito; si devuelve `False` o lanza excepción, el error se propaga. Habilitar el plugin `pytester` y usarlo para ejecutar un escenario de ejemplo fallido con navegador simulado: verificar que el reporte identifica el fallo y su captura; repetir con driver no disponible y con captura fallida, verificando error explícito y ausencia de enlace a archivo inexistente.

```python
def test_screenshot_failure_is_not_success(tmp_path, failing_driver):
    with pytest.raises(RuntimeError, match="captura"):
        capture_screenshot(failing_driver, tmp_path / "scenario.png")
```

- [ ] **Step 2: Declarar dependencias y verificar fallo.** Crear `tests/requirements.txt` con `pytest>=8,<9`, `selenium>=4,<5` y `pytest-html>=4,<5`; instalar solo entonces con `python -m pip install -r tests\requirements.txt`. Ejecutar `python -m pytest tests\selenium\test_evidence.py -v`; esperar fallo por fixture o función aún no implementada.
- [ ] **Step 3: Implementar fixtures y reporte.** Crear el directorio temporal por prueba; arrancar PHP con `TASK_DB_PATH` y credenciales aisladas, esperar disponibilidad HTTP con plazo finito y conservar log si falla. Crear Chrome mediante Selenium Manager o driver compatible disponible, con esperas explícitas; si falla el arranque, reportar el error. Guardar la captura al finalizar el escenario antes de cerrar el navegador, también para fallo de setup cuando ya existe un driver; añadir enlace real al informe HTML. Si capturar falla, marcar explícitamente error en el informe y no inventar imagen. Terminar solamente el servidor y navegador creados por la fixture y limpiar su directorio temporal. Ignorar `reports/`, `.venv/`, `__pycache__/` y `.pytest_cache/`.
- [ ] **Step 4: Comprobar.** Ejecutar `python -m pytest tests\selenium\test_evidence.py -v`; esperar todas las pruebas aprobadas, incluida la comprobación de los informes simulados con fallos.
- [ ] **Step 5: Commit.** `git add tests\requirements.txt tests\selenium\conftest.py tests\selenium\test_evidence.py .gitignore; git commit -m "test: add isolated selenium evidence harness" -m "Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>"`

### Task 4: Seis historias y escenarios Selenium

**Files:**
- Create: `tests/selenium/test_stories.py`, `docs/selenium-stories.md`
- Test: `tests/selenium/test_stories.py`, `tests/http.php`, `tests/tasks.php`

**Interfaces:**
- Consumes: fixtures `base_url` y `browser` de tarea 3; endpoints y formularios de tarea 1; límites de `TaskStore`.
- Produces: funciones pytest `test_login`, `test_create`, `test_read`, `test_update`, `test_delete`, `test_logout`, `test_boundaries`; cada caso parametrizado es un escenario independiente con ID descriptivo y captura. La matriz enlaza cada ID con historia, criterio, resultado e imagen del informe de ejecución.

- [ ] **Step 1: Escribir los escenarios.** En `test_stories.py` usar `WebDriverWait`, selectores por `name`/`id` y texto visible; crear datos solo dentro del servidor aislado de cada escenario. Implementar los siguientes casos con aserciones de estado y persistencia:
  - `test_login`: credenciales correctas; contraseña incorrecta; campos vacíos; visita anónima redirigida.
  - `test_create`: título válido con descripción y sin descripción; título vacío o espacios rechazado sin nueva tarea.
  - `test_read`: lista y detalle muestran título y descripción guardados; ID inexistente muestra «Tarea no encontrada».
  - `test_update`: cambio válido persiste tras volver al detalle; título inválido conserva valores anteriores; ID inexistente se rechaza.
  - `test_delete`: cancelar conserva la tarea; confirmar la elimina de la lista y el detalle pasa a no encontrado; ID inexistente se rechaza.
  - `test_logout`: salida y visita directa posterior a CRUD redirigida a login.
  - `test_boundaries`: título de 120 caracteres y descripción de 5000 se guardan; comprobar en navegador que `maxlength` limita la entrada a 120/5000. Para 121/5001, enviar desde el navegador una petición autenticada con CSRF mediante `fetch` y verificar HTTP 422 y datos sin cambios; incluir caracteres UTF-8 multibyte en un límite aceptado.

- [ ] **Step 2: Ejecutar los escenarios.** Ejecutar `python -m pytest tests\selenium\test_stories.py -v --html=reports\report.html --self-contained-html`. El CRUD ya existe: algunos o todos pueden pasar al primer intento. Investigar cualquier fallo real; no crear fallos artificiales ni reemplazarlos por omisiones.
- [ ] **Step 3: Completar comportamiento faltante.** Ajustar únicamente `public/index.php`, `src/Auth.php` o `src/TaskStore.php` si los casos revelan un defecto; conservar interfaces y restricciones previas. En `docs/selenium-stories.md`, registrar las seis historias del diseño con criterios de aceptación/rechazo y una matriz con cada ID, criterio y ubicación de evidencia; el resultado solo se completa a partir de la ejecución real.
- [ ] **Step 4: Comprobar.** Ejecutar `php tests\tasks.php; php tests\http.php; python -m pytest tests\selenium\test_stories.py -v --html=reports\report.html --self-contained-html`. Esperar todos los escenarios aprobados, informe HTML y una captura identificable por cada escenario ejecutado. Revisar también que la base personal permanezca intacta.
- [ ] **Step 5: Commit.** `git add tests\selenium\test_stories.py docs\selenium-stories.md public\index.php src\Auth.php src\TaskStore.php; git commit -m "test: cover task stories with selenium" -m "Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>"`

### Task 5: Documentación, verificación y entregables externos

**Files:**
- Modify: `README.md`, `docs/selenium-stories.md`
- Test: comandos PHP y pytest; inspección del informe y capturas.

**Interfaces:**
- Consumes: `TASK_LOGIN_USER`, `TASK_LOGIN_PASSWORD_HASH`, `TASK_DB_PATH`; informe y capturas de tarea 3; historias de tarea 4.
- Produces: instrucciones reproducibles en README y matriz con enlaces verificables al tablero y video solo si se publicaron realmente.

- [ ] **Step 1: Documentar ejecución.** En `README.md`, indicar requisitos, creación del hash con `php -r`, configuración de variables de entorno sin escribir credenciales reales, arranque local, instalación de dependencias Python, comandos de pruebas y rutas de informe/capturas. Explicar aislamiento, restricciones locales y resolución de errores de navegador.
- [ ] **Step 2: Ejecutar verificación final.** Ejecutar `php -l src\Auth.php; php -l public\index.php; php tests\tasks.php; php tests\http.php; python -m pytest tests\selenium -v --html=reports\report.html --self-contained-html`. Confirmar códigos de salida, escenarios ejecutados, correspondencia captura-escenario y contenido del informe; registrar cualquier fallo sin atribuir éxito.
- [ ] **Step 3: Preparar tablero y video.** Crear en el proyecto accesible de Jira o Azure DevOps las seis historias y sus criterios, y verificar su visualización. Grabar una demostración real del login, CRUD, ejecución de pruebas e informe; publicar en YouTube o OneDrive y comprobar acceso público sin iniciar sesión. No usar Google Drive. Si faltan plataforma elegida, acceso, permisos o autorización, conservar el material local disponible y marcar esos entregables pendientes, sin fingir enlaces ni publicación.
- [ ] **Step 4: Actualizar trazabilidad.** Incorporar a `docs/selenium-stories.md` resultados de la ejecución y enlaces reales al tablero/video únicamente después de verificar cada uno; de otro modo escribir `Pendiente de acceso o publicación`.
- [ ] **Step 5: Commit.** `git add README.md docs\selenium-stories.md; git commit -m "docs: explain selenium assignment workflow" -m "Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>"`
