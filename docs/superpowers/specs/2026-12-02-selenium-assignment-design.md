# Diseño: asignación de Selenium

## Intención

Entregar una aplicación local de tareas y evidencia reproducible de pruebas automatizadas para una asignación académica. El repositorio ya contiene un CRUD PHP con SQLite, validación, protección CSRF y pruebas PHP; no se debe reemplazar por una aplicación nueva sin necesidad.

## Objetivos y límites

- Conservar y completar el CRUD existente e incorporar inicio y cierre de sesión.
- Definir al menos cinco historias de usuario con criterios de aceptación y rechazo; reflejarlas finalmente en un tablero de Jira o Azure DevOps.
- Automatizar con Python y Selenium WebDriver el inicio de sesión y las cuatro operaciones CRUD, incluyendo casos positivos, negativos y de límites.
- Ejecutar la aplicación y las pruebas en un navegador local; producir un informe HTML y una captura automática por cada escenario, incluidos los fallidos.
- Preparar una demostración y publicarla en YouTube o OneDrive con acceso público.

No son objetivos el despliegue público de la aplicación, la gestión multiusuario, el registro de usuarios, la recuperación de contraseñas ni el uso de Selenium IDE. No se debe presentar una ejecución, un tablero o un video como completados sin evidencia real.

## Restricciones y estado actual

La aplicación actual usa PHP 8.2 o superior, PDO SQLite e iconv; guarda tareas en `var/tasks.sqlite`, fuera de Git. Los títulos son obligatorios y admiten hasta 120 caracteres; las descripciones son opcionales y admiten hasta 5000. Existen pruebas PHP del almacenamiento y de HTTP, pero no hay autenticación ni pruebas Selenium. La aplicación está destinada al uso local.

Jira o Azure DevOps y la publicación pública en YouTube o OneDrive pueden requerir acceso a la plataforma, permisos o acciones del usuario. Google Drive y Selenium IDE están prohibidos.

## Enfoques considerados

1. **Extender el CRUD actual con PHP/SQLite y pruebas Python/Selenium — seleccionado.** Reutiliza código y pruebas existentes, mantiene el alcance local y cumple las tecnologías elegidas; requiere añadir autenticación y aislamiento de pruebas.
2. **Reescribir la aplicación en PHP/SQLite.** Permitirá reorganizarla desde cero, pero duplicaría trabajo, arriesgaría comportamiento existente y no aporta una ventaja necesaria.
3. **Usar otra pila para la aplicación o una herramienta de grabación.** Podría reducir parte del trabajo inicial, pero contradice las tecnologías elegidas o la prohibición de Selenium IDE.

## Diseño propuesto

Extender la aplicación de tareas y proteger el acceso al CRUD mediante sesión de PHP. Para la demostración local, proponer una cuenta de prueba configurada fuera del código versionado, con contraseña almacenada como hash y sin credenciales reales en el repositorio. Regenerar el identificador de sesión al iniciar sesión y destruirla al salir; conservar CSRF, validación y escape de salida. Documentar la configuración y aclarar que el sistema no queda listo para exposición pública.

Usar Python con Selenium WebDriver y un ejecutor de pruebas que produzca HTML. Cada escenario debe disponer de datos aislados y, en una rutina de finalización, intentar guardar una captura con nombre identificable tanto si pasa como si falla; si el navegador o la captura falla, registrar el error explícitamente en el informe sin aparentar éxito. El informe debe identificar escenario, resultado y evidencia disponible. Usar esperas explícitas, limpiar recursos propios y no borrar ni modificar la base de datos personal existente. Mantener las pruebas PHP actuales.

### Historias y criterios propuestos

1. **Inicio de sesión:** como usuario, quiero acceder con mi cuenta para usar mis tareas. Se acepta una sesión con credenciales correctas y acceso al CRUD; se rechazan credenciales incorrectas o campos vacíos y el acceso anónimo al CRUD.
2. **Crear:** como usuario autenticado, quiero crear una tarea. Se acepta un título válido con descripción opcional y la tarea aparece en la lista; se rechaza un título vacío o fuera del límite y una descripción que exceda su límite, sin guardar cambios.
3. **Consultar:** como usuario autenticado, quiero ver la lista y el detalle de una tarea. Se acepta que la lista y el detalle muestren los datos guardados; se rechaza una tarea inexistente con un mensaje apropiado.
4. **Editar:** como usuario autenticado, quiero modificar una tarea existente. Se aceptan cambios válidos y se muestran al consultar de nuevo; se rechazan datos inválidos o una tarea inexistente sin alterar los datos.
5. **Eliminar:** como usuario autenticado, quiero eliminar una tarea tras confirmar. Se acepta que confirmar la elimine y que cancelar la conserve; se rechaza eliminar una tarea inexistente.
6. **Cerrar sesión:** como usuario, quiero salir de mi cuenta. Se acepta que la sesión termine y se solicite autenticación para volver al CRUD; se rechaza el acceso protegido después de salir.

La matriz de escenarios debe vincular historias, criterios, resultados y capturas. Cubrir explícitamente títulos de 120 y 121 caracteres y descripciones de 5000 y 5001, además de entradas vacías y espacios. Cuando las restricciones HTML impidan introducir un valor excesivo, comprobar el límite de la interfaz y verificar el rechazo del servidor por un medio apropiado, sin confundir ambas evidencias.

## Decisiones para quien implemente

Elegir el mecanismo mínimo de configuración de la cuenta local y la forma segura de generar su hash; concretar el ejecutor HTML y el navegador según las herramientas disponibles. Determinar cómo arrancar el servidor con almacenamiento de prueba aislado y cómo recoger evidencias por escenario, incluidos errores de arranque. Documentar comandos, requisitos y ubicación de resultados. La selección de plataforma del tablero y del destino del video, el acceso a ambas y las condiciones concretas de publicación quedan pendientes; no presuponer permisos ni publicar sin acceso.
