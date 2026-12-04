# Autoevaluación Crítica del Ecosistema Tecnológico y Agéntico (ISO/IEC 25010 e ISO/IEC 25059)

| Metadato | Detalle |
| :--- | :--- |
| **Proyecto** | Aseguramiento de la Calidad del Software (UCAB 2026-2) — Equipo M6 |
| **Objeto de Evaluación** | Ecosistema Tecnológico, CI/CD, Agentes y Monitor SQA para *The Blog* |
| **Responsable de Autoevaluación** | José Alejandro Montes de Oca Tineo — Líder Tecnológico / DevOp |
| **Marcos de Referencia** | ISO/IEC 25010 (Calidad de Producto Software) · ISO/IEC 25059 (Calidad de Sistemas con IA) · PACS Equipo M6 |
| **Línea Base Verificada** | Commits `6a73263` (CI), `a1fd8ff` (Agentes), `10a9335` (Monitor), `99acd74` (Docs), `08cab63` (C4) + Migración PostgreSQL Supabase RLS (`2026-12-04`) |

---

## 1. Línea Base Cuantitativa Observada en Producción

Antes de emitir los juicios de calidad, esta autoevaluación parte exclusivamente de los resultados reales ejecutados y verificados en el repositorio `PanzerOg/Blog-Equipo-M6-PACS`:

- **Pipeline CI/CD (`ci-sqa.yml`):** Ejecuciones en verde en `main` y `gh-pages`, con **0 advertencias de ejecución** tras migrar las acciones a Node 24 (`actions/checkout@v5`, `setup-java@v5`, `setup-node@v5`, `upload-artifact@v6`, `download-artifact@v8`).
- **Ejecución Semilla de Pruebas Dinámicas (`10a9335`):** **9/9 aprobadas (`Pass Rate = 100.0%`)**, clasificadas en `@Tag("unitaria")` (`3/3`), `@Tag("integracion")` (`3/3`) y `@Tag("categoria")` (`3/3`, con `1/1` en *Completitud*, *Corrección* y *Pertinencia Funcional*).
- **Cobertura JaCoCo Limpia (`10a9335`):** `38.14%` en líneas, `16.67%` en ramas, `32.09%` en instrucciones y `80.77%` en clases *(nota técnica: en la corrida #1 `6a73263` se observó `39.71%` líneas antes de introducir la limpieza explícita de `target/jacoco.exec` previa a la suite completa; a partir de `10a9335` la cifra es estrictamente determinista)*.
- **Almacén Centralizado "Caja Negra" y Monitores Activos:** Migración ejecutada de Google Sheets hacia **PostgreSQL administrado (Supabase)** con **Row-Level Security (RLS)** en sus 6 tablas (`ci_runs`, `test_executions`, `test_failures`, `jacoco_coverage`, `jira_issues`, `quality_governance_snapshots`) y 2 vistas solo lectura (`v_monitor_tiempo_real`, `v_trazabilidad_fallas_defectos`), Dashboard Web en `https://panzerog.github.io/Blog-Equipo-M6-PACS/` y alertas enriquecidas en Discord. *(Google Sheets queda deprecado solo como archivo histórico de Fase 1 en modo lectura).*
- **Integración Atlassian:** Servidor MCP oficial (`atlassian`, `26 tools enabled`), sincronización automatizada Jira REST API v3 (`scripts/sync_jira_metrics.py`) calculando `PCR` y `Slippage`, más `twg` CLI v1.4.6.

---

## 2. Evaluación bajo ISO/IEC 25010 (Calidad del Ecosistema Tecnológico)

Escala de valoración interna del DevOp: **1** Deficiente · **2** Básico · **3** Funcional · **4** Sólido · **5** Sobresaliente (justificado con evidencia y brechas reales).

| Característica ISO/IEC 25010 | Puntaje | Evidencia y Fortalezas Verificadas | Brechas y Oportunidades de Mejora Identificadas |
| :--- | :---: | :--- | :--- |
| **1. Adecuación Funcional** | **4.8 / 5** | El ecosistema cubre planificación/gestión (Jira API v3 + MCP), pruebas por categoría (`@Tag`), **fallas granulares (`test_failures`) con trazabilidad a `KAN-XX`**, `Lead Time`, `PCR`, `Slippage`, cobertura JaCoCo, línea base Fase 1 y Tasa de Rechazo de IA en BD, asistiendo los 6 procesos SQA de la Sección 13. | Falta automatizar la ejecución E2E sobre el frontend Vue en CI (actualmente se valida con `npm run build` y `npm run lint` diagnóstico). |
| **2. Eficiencia de Desempeño** | **4.5 / 5** | El pipeline completa compilación, 3 corridas segmentadas + suite JaCoCo, build frontend, sincronización Jira/PostgreSQL, despliegue `gh-pages` y notificación Discord con caché Maven/npm; el Dashboard consulta vistas precalculadas en PostgREST cada 60 s sin recargar la página. | Ejecutar 4 veces Maven en backend (`unitaria`, `integracion`, `categoria`, `suite completa`) es aceptable con 9 pruebas, pero deberá vigilarse si la suite supera varios cientos de casos. |
| **3. Compatibilidad (Interoperabilidad y Coexistencia)** | **4.8 / 5** | Interoperabilidad directa basada en estándares REST/HTTP (`PostgREST` de Supabase + `Jira REST API v3` + GitHub Actions + Discord Webhook) sin depender de redirecciones HTTP 302 de Google Apps Script ni edición manual en hojas de cálculo. Google Sheets se mantiene intacto solo como archivo histórico de Fase 1. | La integración nativa *GitHub for Atlassian* en el panel Desarrollo de Jira permanece pendiente de aprobación del Site Admin (`Gabriel López`), mitigada operativamente por Smart Commits (`KAN-XX`), Atlassian MCP y `sync_jira_metrics.py`. |
| **4. Usabilidad** | **4.0 / 5** | El equipo dispone de un tablero web unificado con semáforo (`VERDE`/`AMARILLO`/`ROJO`), tabla viva de **Trazabilidad Fallas ↔ Defectos KAN**, KPIs de Fase 1/Fase 2 y manual definitivo en `docs/MANUAL_MAESTRO_LIDERES_SQA.md`. | Los líderes deben configurar su sesión MCP (`atlassian`) en `%USERPROFILE%\.gemini\config\mcp_config.json` la primera vez y renovar OAuth si caduca. |
| **5. Fiabilidad (Madurez, Tolerancia a Fallos y Recuperabilidad)** | **4.8 / 5** | `application-test.properties` y `@TempDir` aíslan completamente `backend/data/*.json`. PostgreSQL garantiza integridad referencial (`ON DELETE CASCADE`, restricciones `UNIQUE` y `CHECK`), UPSERT transaccional idempotente en `push_to_database.py` / `sync_jira_metrics.py` y caché JSON de respaldo en `gh-pages` ante caídas de red. | `index.html` depende de CDN externo para Chart.js (degrada graciosamente mostrando KPIs y tablas si no carga el gráfico). |
| **6. Seguridad** | **4.8 / 5** | **Acción correctiva ejecutada (`2026-12-04`):** Se eliminó Google Sheets como almacén operativo para cumplir con integridad y control de acceso bajo ISO/IEC 25010. Todas las tablas de Supabase operan en modo **"caja negra"** con **Row-Level Security (RLS)** habilitado, `REVOKE INSERT/UPDATE/DELETE/TRUNCATE` para `anon`/`authenticated` y escritura exclusiva del CI/CD mediante `SUPABASE_SERVICE_KEY` cifrado en GitHub Secrets; el Apps Script webhook quedó deprecado. | El repositorio debe permanecer público para alojar GitHub Pages gratuito; las llaves sensibles (`SUPABASE_SERVICE_KEY`, `JIRA_API_TOKEN`, `DISCORD_WEBHOOK_URL`) nunca salen de GitHub Secrets y el dashboard usa exclusivamente `SUPABASE_ANON_KEY` de solo lectura. |
| **7. Mantenibilidad (Modularidad, Analizabilidad, Modificabilidad)** | **4.8 / 5** | Arquitectura limpia y desacoplada sin copiar scripts manualmente en navegadores: esquema versionado en `database/schema_sqa_supabase.sql`, cliente común `scripts/supabase_client.py`, módulos `collect_ci_metrics.py`, `push_to_database.py`, `sync_jira_metrics.py` y `seed_fase1_governance.py` usando solo la biblioteca estándar de Python. | Requiere ejecutar una única vez `database/schema_sqa_supabase.sql` y `seed_fase1_governance.py` al aprovisionar un nuevo entorno Supabase/PostgreSQL. |
| **8. Portabilidad** | **4.5 / 5** | Las pruebas corren de forma equivalente en Windows 11 local (`mvnw.cmd`, JDK 22 compilando `release 17`, agente `byte-buddy-agent` estático) y en Linux `ubuntu-latest` CI (JDK 17 Temurin); además `schema_sqa_supabase.sql` incluye guía para rol `sqa_ci_writer` en PostgreSQL estándar / Neon. | Los scripts de la guía usan comandos PowerShell pensados para Windows; en macOS/Linux los líderes deben sustituir `.\mvnw.cmd` por `./mvnw`. |

**Promedio global del ecosistema bajo ISO/IEC 25010:** **4.63 / 5.00** *(incrementado desde `4.38 / 5.00` tras eliminar el riesgo de integridad de hojas de cálculo mediante PostgreSQL RLS "caja negra")*.

---

## 3. Evaluación bajo ISO/IEC 25059 (Calidad de Sistemas con IA — Gobernanza Agéntica)

El proyecto incorpora agentes de IA (`Antigravity` + `AGENTS.md` + `.agents/skills/`). Evaluar esta capa bajo los principios de calidad para sistemas basados en IA (**ISO/IEC 25059**) permite evitar riesgos típicos como alucinaciones normativas, pérdida de trazabilidad o automatización destructiva:

| Dimensión ISO/IEC 25059 Aplicada | Valoración | Controles Implementados en el Ecosistema | Evidencia / Mecanismo de Verificación |
| :--- | :---: | :--- | :--- |
| **Controlabilidad y Supervisión Humana (*Human-in-the-Loop*)** | **Alta** | Ningún agente aprueba, cierra o hace push autónomo sin validación humana. `AGENTS.md` declara explícitamente toda salida de IA como propuesta sujeta a arbitraje humano del líder del rol correspondiente. | Protocolo obligatorio en `sqa-tester-dinamico` (*Tabla de Validación de Pertinencia Humana*) y ejecución explícita de `git commit`/`push` por el operador. |
| **Transparencia y Trazabilidad Agéntica** | **Alta** | El comportamiento agéntico no reside en prompts efímeros: está versionado en Git dentro de `AGENTS.md` y `.agents/skills/*/SKILL.md`, vinculando cada acción a un ticket `KAN-XX` y a Confluence `6717610`. | Comentarios reales en `KAN-69` generados vía MCP `atlassian` y mapa explícito de 4 roles en el repositorio. |
| **Robustez frente a Alucinaciones y Verificabilidad** | **Alta** | Regla de *Cero Invención* en `AGENTS.md`: prohíbe inventar endpoints, porcentajes o cláusulas normativas; exige citar archivos inspeccionados, salidas reales de comandos o consultas en vivo vía MCP. | Auditoría cruzada por **Rebeca López (`sqa-escriba-auditor`)**, quien calcula la **Tasa de Rechazo de IA** sobre propuestas de casos y reportes antes de la entrega final. |
| **Seguridad e Integridad de Datos en Operación Agéntica** | **Alta** | Aislamiento duro contra manipulación accidental de persistencia productiva (`backend/data/*.json`) mediante `AGENTS.md`, `TESTING.md` y `@ActiveProfiles("test")`. | Verificaciones locales y en CI mantienen `git diff --stat -- backend/data` limpio (`0` cambios). |
| **Adecuación Funcional de los Agentes por Rol** | **Media-Alta** | Segregación en 4 skills especializados (`tester-dinamico`, `escriba-auditor`, `metricas-monitor`, `lider-general`) alineados a responsabilidades reales del PACS y rúbrica. | Reducción de ambigüedad de contexto al operar sobre tareas acotadas; aún dependiente de que cada líder conecte su sesión MCP personal. |

---

## 4. Análisis Crítico Honesto: Limitaciones Actuales y Hoja de Ruta

Para sostener una defensa técnica rigurosa ante evaluación, se transparenta la evolución de las **5 brechas identificadas** (incluyendo las ya resueltas mediante acción correctiva) rumbo al **14 de diciembre de 2026**:

1. **Cobertura actual de código Backend (`38.14%` líneas, `16.67%` ramas) inferior a la meta objetivo (`60%`):**
   - *Causa real:* El DevOp implementó las 3 suites semilla (9 pruebas) para validar la infraestructura CI/CD, `@Tag` y JaCoCo sin invadir el alcance funcional del Tester.
   - *Plan de cierre:* **Andrés Cardozo** (*Tester*) utilizará la infraestructura montada para añadir baterías unitarias, de integración y de categoría trazadas a `KAN-60`..`KAN-67` y elevar progresivamente el indicador visible en PostgreSQL / Monitor Web.
2. **Validación Frontend acotada a compilación y lint (`npm run build`, `npm run lint` con `continue-on-error`):**
   - *Plan de cierre:* Evaluar con el Tester e incorporar pruebas E2E/componentes clave si se prioriza cobertura de interfaz sobre vistas de *The Blog* (*Adecuación Funcional — Pertinencia*).
3. **Aplicación *GitHub for Atlassian* pendiente en Jira (`Pendiente de configuración`):**
   - *Causa real:* Requiere aprobación del Site Admin de Jira (**Gabriel López**).
   - *Mitigación activa:* No bloquea la trazabilidad porque `scripts/sync_jira_metrics.py` y Atlassian MCP sincronizan directamente Jira REST v3 ↔ PostgreSQL y `KAN-69` ya está trazado.
4. **Riesgo de seguridad e integridad por uso de Google Sheets (`RESUELTO el 2026-12-04`):**
   - *Acción correctiva ejecutada:* Se sustituyó Google Sheets por **PostgreSQL administrado en Supabase (`database/schema_sqa_supabase.sql`)** con **Row-Level Security (RLS)** habilitado en todas las tablas (`ci_runs`, `test_executions`, `test_failures`, `jacoco_coverage`, `jira_issues`, `quality_governance_snapshots`), otorgando escritura exclusiva al pipeline CI/CD (`SUPABASE_SERVICE_KEY`) y acceso estrictamente de solo lectura (`SELECT` con `SUPABASE_ANON_KEY`) al Monitor Web y al equipo. El Apps Script `SqaRealtimeWebhook.gs` quedó marcado como deprecado.
5. **Dependencia de CDN en Chart.js y actualización manual de Apps Script (`PARCIALMENTE RESUELTO`):**
   - *Mitigación:* La dependencia de actualización manual en Apps Script desapareció al pasar el DDL y los scripts a Git. En el Monitor Web, si Chart.js CDN falla, todas las tarjetas KPI, trazabilidad de fallas y tablas siguen funcionando con normalidad.
