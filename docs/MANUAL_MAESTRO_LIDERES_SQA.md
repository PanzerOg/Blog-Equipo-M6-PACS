# Manual Definitivo del Ecosistema SQA — Guía Paso a Paso para Todos los Líderes (Equipo M6)

| Ficha del Documento (ISO/IEC/IEEE 15289) | Detalle |
| :--- | :--- |
| **Propósito** | Manual único, en lenguaje directo y paso a paso desde cero, para que los 4 líderes operen todas las herramientas del proyecto |
| **Equipo Destinatario** | **Gabriel López** (*Líder General*), **Andrés Cardozo** (*Tester*), **Nahomi Abella** (*Métricas*), **Rebeca López** (*Escriba-Auditora*) |
| **Preparado por** | José Alejandro Montes de Oca Tineo — Líder Tecnológico / DevOp (`KAN-69`) |
| **Sistema Bajo Evaluación** | *The Blog* (Backend Java 17 / Spring Boot 3.5.6 + Frontend Vue 3) · Foco: **Adecuación Funcional** (ISO/IEC 25010) |
| **Entrega Final (Módulo 7)** | **Lunes 14 de diciembre de 2026 — 23:55** *(Cierre de ejecuciones: Sábado 12 dic)* |

---

## 1. Cómo funciona todo en 2 minutos (sin tecnicismos)

Ya toda la infraestructura técnica quedó armada, probada y corriendo en la nube. **Ustedes no tienen que configurar servidores, pipelines ni scripts.** Lo único que deben hacer es usar lo que ya está conectado:

1. **En tu computadora (Antigravity IDE):** Abres la carpeta del repositorio y el asistente de IA lee automáticamente las reglas del equipo ([AGENTS.md](../AGENTS.md)) y tu guía de rol (`.agents/skills/`). Además, si conectas el acceso de **Atlassian (MCP)** en 3 minutos, tu asistente puede leer en vivo Jira y Confluence sin que tengas que copiar y pegar tickets a mano.
2. **Al guardar cambios en GitHub (`git push`):** Cada vez que alguien del equipo sube pruebas o cambios al repositorio, **GitHub Actions** despierta automáticamente un robot en la nube que:
   - Corre por separado las pruebas **Unitarias**, de **Integración** y por **Categorías ISO 25010** (*Completitud, Corrección y Pertinencia*).
   - Calcula cuántas líneas y ramas del código quedaron cubiertas (**JaCoCo**) y verifica que el frontend Vue compile sin errores.
3. **Actualización automática en tiempo real:** Sin que nadie mueva un dedo, ese mismo robot sincroniza los defectos de Jira (`KAN`) y envía los resultados de pruebas al instante a:
   - **PostgreSQL en Supabase (RLS "Caja Negra" — solo lectura para el equipo):** Almacena todas las corridas CI, fallas granulares con trazabilidad a `KAN-XX`, cobertura JaCoCo, métricas `PCR`/`Slippage`/`Lead Time` y línea base de Fase 1 sin permitir edición manual (Google Sheets quedó congelado como archivo histórico de Fase 1 por seguridad de datos bajo ISO/IEC 25010).
   - **El Monitor Web en vivo** (consulta las vistas de solo lectura de PostgreSQL para mostrar gráficos, semáforo, trazabilidad de fallas y estado de los 6 procesos SQA).
   - **Discord** (aviso en el canal del equipo con el resultado y los enlaces).

> **Regla fundamental del Proyecto Final:** Nuestro objetivo **NO es corregir el código fuente de *The Blog***, sino probarlo rigurosamente, capturar fallas reales con evidencia verificable, hacer **Análisis de Causa Raíz (RCA)** y demostrar trazabilidad entre los defectos estáticos de la Fase 1 (`KAN-60` a `KAN-67`) y las pruebas dinámicas de esta Fase 2.

---

## 2. Enlaces Oficiales del Ecosistema (Guárdalos en Favoritos)

| Herramienta | Enlace Directo | Para qué la usas |
| :--- | :--- | :--- |
| **Monitor Web en Tiempo Real** | https://panzerog.github.io/Blog-Equipo-M6-PACS/ | Ver el Semáforo (`VERDE`/`AMARILLO`/`ROJO`), gráficos JaCoCo, desglose ISO 25010, PCR Jira y fallas en vivo desde PostgreSQL RLS |
| **Esquema PostgreSQL (RLS Caja Negra)** | https://github.com/PanzerOg/Blog-Equipo-M6-PACS/blob/main/database/schema_sqa_supabase.sql | Consultar la estructura de tablas, vistas de solo lectura (`v_monitor_tiempo_real`, `v_trazabilidad_fallas_defectos`) y políticas RLS |
| **Archivo Histórico Sheets (Fase 1 · Solo Lectura)** | https://docs.google.com/spreadsheets/d/1J43xxO0YiiuszPSXeSoiPlpE4fHGS6JPRqDo9Q19mVU/edit | Archivo histórico congelado de la línea base de Fase 1 (cierre de escritura dinámica por seguridad) |
| **Dashboard Sheets Fase 1** | https://noashigod.github.io/Dashboard_SQA_M6_sheet/ | Referencia de métricas iniciales de Jira |
| **Repositorio GitHub** | https://github.com/PanzerOg/Blog-Equipo-M6-PACS | Código, pruebas automatizadas, manuales y entregables DevOp |
| **GitHub Actions (Robot CI)** | https://github.com/PanzerOg/Blog-Equipo-M6-PACS/actions | Ver corridas, ejecutar pruebas bajo demanda (`Run workflow`) y descargar reportes |
| **Tablero Jira (`KAN`)** | https://sqa-team-m6.atlassian.net/jira/software/projects/KAN/boards | Gestionar hallazgos (`KAN-60`..`KAN-67`), tareas y tickets dinámicos |
| **Confluence Hub (Ecosistema)** | https://sqa-team-m6.atlassian.net/wiki/spaces/ASEGURAMIE/pages/6717610 | Página `05. Ecosistema Tecnológico, Métricas y Gobernanza` |
| **Confluence 05.1 — Arquitectura UML** | https://sqa-team-m6.atlassian.net/wiki/x/AgA-AQ | Diagramas UML del ecosistema y matriz de 6 procesos SQA (listo para el informe) |
| **Confluence 05.2 — Autoevaluación** | https://sqa-team-m6.atlassian.net/wiki/x/AYA-AQ | Evaluación crítica bajo ISO/IEC 25010 e ISO/IEC 25059 |
| **Confluence 05.3 — Arquitectura Agéntica C4** | https://sqa-team-m6.atlassian.net/wiki/x/AoBIAQ | Modelo C4 con bucle agéntico de decisión, revisión y autocorrección |

---

## 3. Arranque Desde Cero en Tu Computadora (5 pasos, una sola vez)

Sigue estos pasos hoy mismo antes de trabajar en equipo:

1. **Descarga o actualiza el repositorio:**
   Abre PowerShell (Windows) o Terminal (macOS/Linux):
   ```powershell
   git clone https://github.com/PanzerOg/Blog-Equipo-M6-PACS.git
   cd Blog-Equipo-M6-PACS
   ```
   *(Si ya lo descargaste antes, entra a la carpeta y ejecuta `git pull origin main` para traer todo lo nuevo).*

2. **Abre la carpeta raíz en Antigravity / Antigravity IDE:**
   Abre exactamente la carpeta `Blog-Equipo-M6-PACS`. Al hacerlo, Antigravity cargará solo `AGENTS.md` y los 4 skills de tu equipo.

3. **Identifícate en Git con tu correo UCAB:**
   ```powershell
   git config user.name "Tu Nombre"
   git config user.email "tu.correo@est.ucab.edu.ve"
   ```

4. **Conecta Atlassian MCP (para que tu agente lea Jira y Confluence en vivo):**
   - Abre el archivo de configuración global:
     - Windows: `%USERPROFILE%\.gemini\config\mcp_config.json`
     - macOS/Linux: `~/.gemini/config/mcp_config.json`
   - Agrégale el bloque `"atlassian"` (si ya tienes otros servidores dentro de `"mcpServers"`, solo añade esa entrada):
     ```json
     {
       "mcpServers": {
         "atlassian": {
           "url": "https://mcp.atlassian.com/v2/mcp"
         }
       }
     }
     ```
   - Guarda el archivo. En Antigravity ve a **MCP Servers → Refresh → Authenticate** junto a `atlassian`, inicia sesión con tu correo UCAB de `sqa-team-m6.atlassian.net` y confirma que aparezca en verde (`26 tools enabled`).
   - *Nota importante:* Si otro día ves que Jira/Confluence da error de sesión vencida (`refresh_token is invalid`), solo repite **Sign out / Authenticate** en el panel de MCP Servers y listo.

5. **(Solo para Andrés — Tester) Precalienta Maven en casa con buen Wi-Fi:**
   Antes de ir a la UCAB o empezar a programar pruebas, corre una vez esto desde `backend/` para que Java descargue sus librerías a tu disco:
   ```powershell
   cd backend
   .\mvnw.cmd test
   cd ..
   ```
   *(En macOS/Linux escribe `./mvnw test` en lugar de `.\mvnw.cmd test`).*

---

## 4. Plan de Choque de las Últimas 2 Semanas (Rumbo al 14 de diciembre)

Para recuperar la semana sin avances y llegar sin apuros al cierre, trabajaremos con fechas de corte estrictas (*timeboxing*):

| Hito / Cadencia | Fecha / Margen | Qué hacemos y quién participa | Evidencia generada |
| :--- | :--- | :--- | :--- |
| **Stand-ups diarios (10 min)** | Todos los días | Todo el equipo sincroniza qué caso subió Andrés, qué midió Nahomi y qué auditó Rebeca | Jira actualizado + alertas Discord |
| **Corte técnico (-72 horas)** | **Viernes 11 dic** | Andrés consolida las suites dinámicas finales; José valida la arquitectura agéntica con Rebeca para iniciar auditoría formal | Últimas corridas en GitHub Actions y Sheets |
| **Congelación de pruebas (-48 horas)** | **Sábado 12 dic** | **Se detiene la creación de pruebas nuevas.** Las últimas 48 h se dedican 100% al **Análisis de Causa Raíz (RCA)**, matriz de trazabilidad Estática ↔ Dinámica y dictamen final del PACS | Informe RCA, matriz de trazabilidad y Tasa de Rechazo de IA |
| **Transferencia entre roles (45 min)** | **Post-entrega / pre-exposición** | Cada uno explica en 8–10 minutos al resto cómo operó su parte (pruebas, métricas, auditoría IA, gestión y DevOps) para dominar el proyecto completo | Preparación individual para exposición y parcial |

---

## 5. Qué Te Toca Hacer HOY — Guía Exacta por Integrante

### 5.1 Andrés Cardozo — Líder Funcional / Tester (`sqa-tester-dinamico`)
Tu trabajo es convertir los requisitos y los **8 hallazgos de código de Fase 1 (`KAN-60` a `KAN-67`)** en pruebas reales automatizadas y evaluar si los casos que propone la IA tienen sentido.

1. **Abre tu chat en Antigravity con el workspace cargado y pega este prompt:**
   > *"Usa el skill `sqa-tester-dinamico`. Consulta en Jira vía MCP los hallazgos `KAN-60` al `KAN-67`, lee las clases reales en `backend/src/main/java/com/software/spring/` y construye la Tabla de Especificaciones (Adecuación Funcional × técnicas ISO/IEC/IEEE 29119-4) para [Módulo/Historia de Usuario], junto con la Tabla de Validación de Pertinencia Humana."*
2. **Revisa como humano antes de aceptar código (obligatorio):**
   - No aceptes a ciegas los casos generados por la IA. Marca en la **Tabla de Validación de Pertinencia Humana** si cada caso fue `Aceptado`, `Ajustado` o `Rechazado` y explica el motivo (eso le permite a Rebeca calcular la **Tasa de Rechazo de IA**).
3. **Respeta las 3 reglas de oro de [backend/TESTING.md](../backend/TESTING.md):**
   - **PROHIBIDO leer, escribir o borrar archivos de `backend/data/*.json`** desde pruebas (para no dañar los datos base de *The Blog*).
   - Usa `@ActiveProfiles("test")` o `@TempDir` en pruebas de integración (los datos de prueba van solos a `backend/target/test-data/`).
   - Etiqueta **cada prueba nueva** con `@Tag("unitaria")`, `@Tag("integracion")` o `@Tag("categoria")` *(acompañada de `@Tag("completitud")`, `@Tag("correccion")` o `@Tag("pertinencia")` y con esa palabra en el nombre del método, por ejemplo `completitud_crearComentarioValido`, para que el tablero los cuente automáticamente)*.
4. **Si una prueba descubre un fallo real del sistema:** No modifiques el código de *The Blog*; documenta en la prueba el comportamiento esperado vs. el fallo real y crea un ticket tipo `Error` en Jira (`KAN`, etiqueta `fase:dinamica`).
5. **Prueba localmente y sube a GitHub:**
   ```powershell
   cd backend
   .\mvnw.cmd test -Dgroups=unitaria -DfailIfNoTests=true
   .\mvnw.cmd test -Dgroups=integracion -DfailIfNoTests=true
   .\mvnw.cmd test -Dgroups=categoria -DfailIfNoTests=true
   .\mvnw.cmd clean test jacoco:report
   cd ..
   git diff --stat -- backend/data   # Debe salir vacío
   git add backend/src/test/
   git commit -m "KAN-60 Agregar pruebas dinamicas para ..."
   git push origin main
   ```
6. **Levantar el entorno de pruebas aislado con datos ficticios y ejecutar Newman (`KAN-81` y `KAN-82`):**
   - **Entorno completo (Vue `:8081` + Spring Boot `:8080` con perfil `testenv`):**
     ```powershell
     .\scripts\start-test-env.ps1 -ResetData
     ```
     - Abre `http://localhost:8081/autenticacion` en tu navegador.
     - Datos aislados en `backend/target/env-sistema-data/` *(nunca toca `backend/data/*.json`)*.
     - **Cuenta Admin (`CP-02` anuncios):** usuario `admin` / clave `AdminTest123!`
     - **Cuentas Usuario ficticias (`CP-04`, `CP-05`):** `andres.tester` / `TestBlog2026!` y `maria.ficticia` / `TestBlog2026!` *(también puedes crear más en `/registro`)*.
   - **Suite Newman de contratos API (`CP-01`..`CP-05` para `KAN-81`):**
     ```powershell
     .\scripts\run-newman.ps1
     ```
     - Genera los reportes `backend/target/newman-reports/newman-junit.xml` y `newman-report.json`.
     - También se ejecuta automáticamente en GitHub Actions y deja descargable el artefacto **`sqa-newman-reports`**.

---

### 5.2 Nahomi Abella — Líder de Métricas (`sqa-metricas-monitor`)
Tu trabajo es analizar los datos reales almacenados en **PostgreSQL (Supabase con RLS en modo "Caja Negra")** y contrastarlos con el Monitor Web para sustentar las decisiones del equipo con métricas de Proyecto, Proceso y Producto.

> **Por qué cambiamos Google Sheets por PostgreSQL RLS ("Caja Negra"):** Por seguridad e integridad de las métricas bajo **ISO/IEC 25010**, ninguna hoja editable puede centralizar datos oficiales de SQA. En Supabase solo el robot de GitHub Actions puede escribir (`INSERT`/`UPDATE`); todo el equipo tiene acceso estrictamente de **solo lectura (`SELECT`)**, evitando alteraciones manuales y conservando Google Sheets únicamente como archivo histórico de Fase 1.

1. **Acceso seguro que te comparte José (y qué NO se comparte):**
   - José te entregará únicamente: el enlace del **Monitor Web** (`https://panzerog.github.io/Blog-Equipo-M6-PACS/`), la URL del proyecto (`SUPABASE_URL`) y la **`Publishable key` (`sb_publishable_...`)** de solo lectura.
   - *(Regla de seguridad: La `Secret key` `sb_secret_...` permanece protegida en los secretos de GitHub Actions y nunca se comparte ni se sube al código).*
2. **Cómo usar y consultar los datos (3 formas):**
   1. **Monitor Web en vivo (`https://panzerog.github.io/Blog-Equipo-M6-PACS/`):** Consulta automáticamente en modo solo lectura las vistas `v_monitor_tiempo_real`, `v_trazabilidad_fallas_defectos`, `jira_issues` y `quality_governance_snapshots`. Ahí ves el Semáforo, cobertura JaCoCo, desglose ISO 25010, **PCR Jira**, **Slippage promedio**, **Lead Time** y la tabla de **Trazabilidad de Fallas y Defectos Activos (`KAN-XX`)**.
   2. **Consultas directas vía REST API / Python (`Solo Lectura`):** Si necesitas exportar tablas o hacer cálculos propios, consulta `GET <SUPABASE_URL>/rest/v1/<vista_o_tabla>` enviando únicamente la cabecera `apikey: <sb_publishable_...>` *(no envíes `Authorization: Bearer` con llaves `sb_publishable_*`)*. Tablas y vistas recomendadas:
      - `v_monitor_tiempo_real` (métricas consolidadas por corrida CI)
      - `v_trazabilidad_fallas_defectos` (detalle de cada falla enlazada a su ticket `KAN-XX`)
      - `jira_issues` (sincronización de defectos, estados, `PCR` y `Slippage`)
      - `test_failures` (mensajes de falla y trazas unitarias/integración)
      - `quality_governance_snapshots` (línea base Fase 1 y Tasa de Rechazo de IA)
   3. **Google Sheets (Archivo Histórico Fase 1):** Consúltalo solo como referencia histórica para comparar la evolución frente a la línea base de Fase 1 (`ICR 35.6%`, `DDA 24.6%`, `TDT 100%`).
3. **Verificación pre y post carga (control de calidad de datos):**
   - Cada vez que Andrés haga un `push` (o corran un `Run workflow` en Actions), verifica que el número de pruebas en el **Monitor Web / vista `v_monitor_tiempo_real`** coincida con GitHub Actions y Discord. Si hay fallos, valida que aparezcan en `v_trazabilidad_fallas_defectos` sin maquillar los datos.
4. **Usa tu agente en Antigravity:**
   > *"Usa el skill `sqa-metricas-monitor`. Consulta en Jira vía MCP todas las incidencias de `KAN`, lee las vistas de solo lectura de PostgreSQL (`v_monitor_tiempo_real`, `v_trazabilidad_fallas_defectos`, `jira_issues`, `quality_governance_snapshots`) y el último reporte de Surefire/JaCoCo para generar el cuadro consolidado de métricas (Proyecto PCR/Slippage, Proceso TDT/Lead Time y Producto ISO 25010) comparando contra la línea base de Fase 1."*

---

### 5.3 Rebeca López — Escriba y Auditora (`sqa-escriba-auditor`)
Tu trabajo es auditar todo lo que generemos (documentos, salidas de IA y evidencias), verificar que no existan inventos (*alucinaciones*) ni citas inválidas a normas, y entregar la **Tasa de Rechazo de IA**.

1. **Dónde ya tienes listas nuestras entregas técnicas:**
   - **Confluence `05.1`** (*Arquitectura UML*): https://sqa-team-m6.atlassian.net/wiki/x/AgA-AQ
   - **Confluence `05.2`** (*Autoevaluación ISO 25010 e ISO 25059*): https://sqa-team-m6.atlassian.net/wiki/x/AYA-AQ
   - **Evidencias DevOp en Google Docs:** link compartido por José.
2. **Dónde descargar evidencias inmutables de ejecución:**
   - Entra a **GitHub → Actions → última corrida en verde → sección Artifacts** (abajo) y descarga **`sqa-backend-reports`** (contiene los XML de Surefire y el reporte HTML interactivo `jacoco/index.html`) y **`sqa-final-metrics`**.
3. **Auditoría de IA y cálculo de Tasa de Rechazo:**
   - Recoge con Andrés las tablas de *Validación de Pertinencia Humana* y lleva una bitácora corta de casos rechazados o corregidos a la IA (`Tasa de Rechazo IA % = (Rechazados / Total evaluado) * 100`).
4. **Usa tu agente en Antigravity:**
   > *"Usa el skill `sqa-escriba-auditor`. Audita las páginas de Confluence (`6717610`, `20905986`, `20938753`, `6914049`), los tickets de `KAN` y las salidas recientes del Tester; verifica los 4 controles anti-alucinación, metadatos ISO 15289 y calcula la matriz de Tasa de Rechazo de IA."*

---

### 5.4 Gabriel López — Líder General (`sqa-lider-general`)
Tu trabajo es gobernar el cronograma (*timeboxing*), vigilar en vivo los 6 procesos SQA, destrabar cualquier cuello de botella entre roles y dirigir el Análisis de Causa Raíz final.

1. **Monitoreo diario en 30 segundos:**
   - Mira el canal de **Discord** después de cada push, o abre `https://panzerog.github.io/Blog-Equipo-M6-PACS/` para ver el estado en vivo de **Planificación, Ejecución, Dirección, Monitoreo, Control y Evaluación**.
2. **Acción rápida que solo tú puedes aprobar como Site Admin en Jira (2 minutos):**
   - La app **`GitHub for Atlassian`** quedó marcada en Jira como *"Pendiente de configuración"*. Para activarla:
     1. Entra a `https://sqa-team-m6.atlassian.net` → **Configuración (engranaje) → Aplicaciones → Administrar aplicaciones** *(o desde el menú **Desarrollo → Conexiones → GitHub for Atlassian → Configurar**)*.
     2. Autoriza la conexión al repositorio **`PanzerOg/Blog-Equipo-M6-PACS`**.
     3. Con eso, los commits con `KAN-60`, `KAN-69`, etc., aparecerán enlazados automáticamente dentro del panel derecho **Desarrollo** de cada ticket.
3. **Usa tu agente en Antigravity para tu seguimiento ejecutivo:**
   > *"Usa el skill `sqa-lider-general`. Consulta todo el tablero `KAN` en Jira vía MCP agrupado por rol y estado y genera el reporte ejecutivo de cumplimiento frente a los objetivos SMART del PACS (`PCR >= 80%`, `ICR >= 85%`, `DDA <= 15%`) y plan de corte a 48 horas."*

---

## 6. Cómo Leer el Semáforo SQA y Qué Hacer Si Algo Falla

### Significado del Semáforo (`quality_gate`)
- **VERDE:** Todas las pruebas ejecutadas aprobaron (`0` fallos, `0` errores, `0` omitidas), la cobertura de líneas JaCoCo cumple el piso mínimo técnico (`>= 30%`; meta del equipo `>= 60%`) y el frontend compiló bien.
- **AMARILLO:** No hay pruebas fallidas, pero hay casos omitidos (`skipped > 0`), la cobertura cayó por debajo de `30%`, o algún job cerró con advertencia parcial.
- **ROJO:** Falló al menos una prueba (`failures + errors > 0`), no se ejecutaron pruebas (`tests_total == 0`) o falló la compilación backend/frontend en CI.

### Solución Rápida de Problemas Comunes (FAQ)
1. **El robot de GitHub Actions salió en ROJO:**
   Haz clic en el enlace azul del mensaje de **SQA CI/CD Bot** en Discord. Te lleva directo al paso que falló (`1. Unitarias`, `2. Integracion`, `3. Categorias`, `4. JaCoCo` o `Frontend Build`). También puedes revisar la pestaña **Summary** de esa corrida para ver exactamente qué test falló.
2. **Cómo demostrar pruebas de Confirmación vs. Regresión sin cambiar código:**
   - **Confirmación (re-testing puntual):** `.\mvnw.cmd test -Dgroups=correccion` o `.\mvnw.cmd test -Dtest=NombreDeTuTest`
   - **Regresión completa repetible:** Entra a **GitHub → Actions → `SQA CI - Pruebas Dinamicas y Calidad` → `Run workflow`** y dispara toda la suite en vivo las veces que quieras.
3. **El agente dice que Atlassian MCP falló con `refresh_token is invalid`:**
   Es normal cuando pasan varios días sin usarlo. En Antigravity abre **MCP Servers → `atlassian` → Sign out / Authenticate**, vuelve a iniciar sesión y confirma `26 tools enabled`.
4. **Uso Mac o Linux, no Windows:**
   En todos los comandos dentro de `backend/`, sustituye `.\mvnw.cmd` por `./mvnw`. Todo lo demás funciona igual.
