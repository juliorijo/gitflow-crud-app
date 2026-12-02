# Historias y trazabilidad

| Historia | Aceptación | Rechazo | Escenarios Selenium | Jira |
|---|---|---|---|---|
| Iniciar sesión | Credenciales correctas permiten acceder a las tareas; se acepta el mínimo de un carácter en usuario y contraseña. | Se rechazan credenciales incorrectas o vacías y el acceso anónimo. | `test_login[valid]`, `[wrong]`, `[empty]`, `[anonymous]`; `test_login_accepts_shortest_required_credentials` | [SEL-1](https://pruebaselenium.atlassian.net/browse/SEL-1) |
| Crear tarea | Un título válido con o sin descripción crea una tarea visible; se acepta el título mínimo y los máximos de 120 caracteres y 5000 caracteres. | Título vacío, solo espacios y valores que exceden cualquiera de los máximos no crean una tarea. | `test_create[described]`, `[optional]`, `[minimum_title]`, `[blank]`, `[spaces]`; `test_boundaries[valid]`, `[title_over]`, `[description_over]`, `[html_limits]` | [SEL-2](https://pruebaselenium.atlassian.net/browse/SEL-2) |
| Consultar tarea | Lista y detalle muestran los datos guardados; el primer ID válido es 1. | Una tarea inexistente o el ID 0 muestra un error y no presenta datos de otra tarea. | `test_read[existing]`, `[missing]`, `[minimum_id]`, `[below_minimum_id]` | [SEL-3](https://pruebaselenium.atlassian.net/browse/SEL-3) |
| Editar tarea | Los cambios válidos persisten; se aceptan títulos de hasta 120 y descripciones de hasta 5000 caracteres, y el ID mínimo 1. | Datos inválidos, límites excedidos, ID 0 o una tarea inexistente no alteran registros. | `test_update[valid]`, `[invalid]`, `[missing]`; `test_update_boundaries[title_at_limit]`, `[title_over_limit]`, `[description_at_limit]`, `[description_over_limit]`, `[id_at_minimum]`, `[id_below_minimum]` | [SEL-4](https://pruebaselenium.atlassian.net/browse/SEL-4) |
| Eliminar tarea | Confirmar elimina; cancelar conserva; el ID mínimo 1 se procesa correctamente. | Una tarea inexistente o el ID 0 no elimina registros. | `test_delete[confirm]`, `[cancel]`, `[missing]`; `test_delete_boundaries[minimum_id]`, `[below_minimum_id]` | [SEL-5](https://pruebaselenium.atlassian.net/browse/SEL-5) |
| Cerrar sesión | Salir finaliza la sesión e impide acceder a las tareas sin autenticarse de nuevo. | Un token CSRF de 63 caracteres (en vez de 64) se rechaza y mantiene la sesión activa. | `test_logout[valid]`, `[short_csrf]` | [SEL-6](https://pruebaselenium.atlassian.net/browse/SEL-6) |

La suite Selenium contiene 34 escenarios de navegador: caminos felices, negativos y límites para login, lectura, creación, edición, eliminación y cierre de sesión. Los límites de creación se comprueban en el navegador y en el servidor: título de 120/121 caracteres y descripción de 5000/5001. La edición prueba también los valores exactos y excedidos, y los IDs 1/0 en lectura, edición y eliminación. Cada escenario genera una captura automática; el informe HTML enlaza las 34 capturas y conserva errores de inicialización o captura como fallos explícitos. Las 42 pruebas de `python -m pytest tests` incluyen además las pruebas de configuración y evidencia.

**Jira:** proyecto [Pruebas Selenium (`SEL`)](https://pruebaselenium.atlassian.net/browse/SEL) creado como Scrum gestionado por el equipo. Las seis historias están registradas en Jira con sus criterios de aceptación/rechazo y cobertura Selenium.

**Evidencia de ejecución:** [SEL-7](https://pruebaselenium.atlassian.net/browse/SEL-7) contiene `report.html` y `evidencia-selenium.zip`, que incluye el informe y las 34 capturas.

**Video público en YouTube o OneDrive:** pendiente de elección de destino y acceso.
