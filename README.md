# Mis tareas

Aplicación sencilla para organizar tareas con PHP y SQLite.

## Requisitos

- PHP 8.2 o superior con las extensiones `pdo_sqlite` e `iconv`.
- Python 3.10 o superior y Chrome o Chromium para las pruebas Selenium.

## Ejecutar

Configura un usuario local y un hash de contraseña en el entorno. En PowerShell, por ejemplo, genera el hash con el siguiente comando usando una contraseña de prueba:

```powershell
$env:TASK_LOGIN_USER = 'demo'
$env:TASK_LOGIN_PASSWORD_HASH = php -r 'echo password_hash($argv[1], PASSWORD_DEFAULT);' 'clave-prueba'
$phpExt = Join-Path (Split-Path (Get-Command php).Source) 'ext'
$phpArgs = @('-d', "extension_dir=$phpExt", '-d', 'extension=pdo_sqlite')
php @phpArgs -S localhost:8000 -t public
```

Abre <http://localhost:8000> e inicia sesión con el usuario y la contraseña elegidos. La aplicación crea `var/tasks.sqlite` automáticamente; PHP necesita permiso de escritura en el directorio del proyecto. `var/` no se publica ni se incluye en Git. La variable opcional `TASK_DB_PATH` permite elegir otra base SQLite; el directorio de destino debe existir.

## Pruebas

En PowerShell, carga la extensión SQLite en cada ejecución de PHP si tu `php.ini` no la habilita:

```powershell
$phpExt = Join-Path (Split-Path (Get-Command php).Source) 'ext'
$phpArgs = @('-d', "extension_dir=$phpExt", '-d', 'extension=pdo_sqlite')
php @phpArgs tests\tasks.php
php @phpArgs tests\http.php
python -m pip install -r tests/requirements.txt
python -m pytest tests -v --html=reports\report.html --self-contained-html
```

Las pruebas Selenium inician servidores locales y bases de datos temporales independientes; no modifican `var/tasks.sqlite`. Selenium Manager necesita un controlador de Chrome compatible; si no está disponible, instala uno compatible o permite que Selenium Manager lo obtenga. El informe está en `reports/report.html` y enlaza las capturas automáticas de `reports/screenshots/`. Un fallo del navegador o de captura se indica explícitamente en el informe. Consulta las historias y criterios en `docs/selenium-stories.md`.

El uso de `-d` habilita `pdo_sqlite` solo para ese proceso, sin cambiar la configuración global de PHP. Para no repetir estos argumentos, habilita la extensión y configura `extension_dir` en el `php.ini` que usa PHP CLI. No guardes credenciales reales en el repositorio. La aplicación es solo local y no proporciona gestión multiusuario; no la expongas a internet.

## Flujo de trabajo

Las ramas permanentes son `dev/developer`, `qa` y `main`. Cada cambio se desarrolla en una rama `feature/` o `hotfix/` y se propone mediante tres pull requests: primero a desarrollo, luego a QA y finalmente a `main`. Antes de cada integración se comprueban las pruebas en GitHub Actions. Las ramas de trabajo se conservan como evidencia del flujo.
