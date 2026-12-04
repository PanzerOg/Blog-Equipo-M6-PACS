# Arquitectura UML del Ecosistema Tecnológico y Agéntico SQA

| Metadato ISO/IEC/IEEE 15289 | Valor |
| :--- | :--- |
| **Proyecto** | Aseguramiento de la Calidad del Software (UCAB 2026-2) — Equipo M6 |
| **Sistema Bajo Evaluación (SUT)** | *The Blog* (`PanzerOg/Blog-Equipo-M6-PACS`) — Java 17 / Spring Boot 3.5.6 + Vue 3 |
| **Característica Focal (ISO/IEC 25010)** | Adecuación Funcional (*Completitud, Corrección y Pertinencia Funcional*) |
| **Autor / Rol Responsable** | José Alejandro Montes de Oca Tineo — Líder Tecnológico / DevOp |
| **Estándares de Referencia** | ISO/IEC/IEEE 42010 (Arquitectura), ISO/IEC 25010, ISO/IEC 25059, ISO/IEC/IEEE 29119, ISO/IEC/IEEE 15289 |
| **Trazabilidad Jira / Confluence** | Epic / Tarea DevOp `KAN-69` · Confluence Hub ID `6717610` |
| **Versión / Estado** | v1.1 — Implementado en Producción (`main` + `gh-pages` + PostgreSQL Supabase RLS "Caja Negra") |

---

## 1. Propósito Arquitectónico

Este documento describe la arquitectura integrada del ecosistema tecnológico SQA del Equipo M6, mostrando cómo se articulan los **5 roles humanos**, los **agentes de IA gobernados** (`Antigravity` + `AGENTS.md` + skills en `.agents/skills/`), el **servidor MCP oficial de Atlassian**, el **pipeline CI/CD en GitHub Actions**, la **Base de Datos Relacional PostgreSQL (Supabase) con Row-Level Security (RLS)** en modo *"caja negra"* (`database/schema_sqa_supabase.sql`) y los **monitores automáticos en tiempo real** (**Dashboard Web `gh-pages`** y **Discord**), asistiendo directamente los 6 procesos de gestión SQA de la Sección 13 (*Planificación, Ejecución, Dirección, Monitoreo, Control y Evaluación*).

*(Nota: Google Sheets fue deprecado operativamente por seguridad e integridad ISO/IEC 25010 y permanece únicamente como archivo histórico de Fase 1 en modo solo lectura).*

---

## 2. Diagrama 1 — Arquitectura de Componentes (Capa Humana, Agéntica, MCP, CI/CD y Monitor)

```mermaid
flowchart TB
  subgraph HUM["Capa Humana - 5 Lideres Equipo M6"]
    LG["Gabriel Lopez - Lider General"]
    LF["Andres Cardozo - Tester Dinamico"]
    LM["Nahomi Abella - Lider de Metricas"]
    EA["Rebeca Lopez - Escriba Auditora"]
    DV["Jose Montes de Oca - DevOp"]
  end

  subgraph AGT["Capa Agentica Gobernada - Antigravity IDE"]
    AG["AGENTS.md - Aislamiento JSON y Cero Alucinacion"]
    SK_T["Skill sqa-tester-dinamico"]
    SK_E["Skill sqa-escriba-auditor"]
    SK_M["Skill sqa-metricas-monitor"]
    SK_G["Skill sqa-lider-general"]
    SUT["SUT The Blog - backend Spring Boot y frontend Vue 3"]
  end

  subgraph INT["Capa de Integracion y Trazabilidad"]
    MCP["Atlassian MCP - mcp.atlassian.com - 26 tools"]
    TWG["TWG CLI v1.4.6 - Atlassian OAuth"]
    GIT["Repositorio GitHub - PanzerOg/Blog-Equipo-M6-PACS"]
  end

  subgraph CI["Capa CI/CD - GitHub Actions Ubuntu Runner"]
    J_BE["Job backend-pruebas-sqa - Unitaria Integracion Categoria JaCoCo"]
    J_FE["Job frontend-validacion - npm ci build lint"]
    PY["Colector scripts/collect_ci_metrics.py - Fallas granulares y Lead Time"]
    SYNC["Sincronizadores sync_jira_metrics.py y push_to_database.py (CI_Writer)"]
    J_MON["Job publicar-monitor-vivo - Consolidacion y Semaforo SQA"]
    J_DIS["Job notificar-discord - Embed Enriquecido"]
  end

  subgraph MON["Capa de Almacenamiento Caja Negra y Monitor en Tiempo Real"]
    JIRA["Jira Cloud - Tablero KAN y Defectos KAN-60..69"]
    CONF["Confluence Cloud - Hub Ecosistema 6717610"]
    PG["PostgreSQL Supabase RLS - ci_runs, test_failures, jacoco_coverage, jira_issues, snapshots"]
    GHP["Monitor Web en Vivo - gh-pages (Dashboard_Reader solo SELECT anon)"]
    DISC["Discord Canal SQA - SQA CI/CD Bot"]
  end

  LG --> SK_G
  LF --> SK_T
  LM --> SK_M
  EA --> SK_E
  DV --> AG

  SK_G & SK_T & SK_M & SK_E --> AG
  AG --> SUT
  SK_G & SK_T & SK_M & SK_E --> MCP
  DV --> TWG
  MCP --> JIRA
  MCP --> CONF
  TWG --> JIRA

  SUT --> GIT
  GIT --> J_BE
  GIT --> J_FE
  J_BE --> PY
  PY --> J_MON
  J_FE --> J_MON
  J_MON --> SYNC
  JIRA -- "API REST v3 (Basic Auth)" --> SYNC
  SYNC -- "UPSERT HTTPS service_role (CI_Writer)" --> PG
  PG -- "Vistas solo SELECT llave anon (Dashboard_Reader)" --> GHP
  J_MON --> GHP
  J_MON --> J_DIS
  J_DIS --> DISC
```

---

## 3. Diagrama 2 — Secuencia End-to-End (Del Diseño Asistido por IA a PostgreSQL RLS y Monitor en Tiempo Real)

```mermaid
sequenceDiagram
  autonumber
  actor Tester as Lider Funcional / Tester
  participant Agente as Antigravity + Skill
  participant MCP as Atlassian MCP
  participant Local as Maven Wrapper Local
  participant Git as GitHub main
  participant CI as GitHub Actions
  participant Py as collect + sync_jira + push_db
  participant JiraAPI as Jira REST API v3
  participant DB as PostgreSQL Supabase (RLS Caja Negra)
  participant Pages as GitHub Pages (Dashboard_Reader anon)
  participant Disc as Discord Webhook

  Tester->>Agente: Solicita casos JUnit 5 segun KAN-60..67
  Agente->>MCP: Lee defectos e incidencias en Jira KAN y Confluence
  MCP-->>Agente: Contexto real verificado del SUT
  Agente-->>Tester: Propuesta casos + Tabla Validacion Pertinencia Humana
  Tester->>Local: Ejecuta ./mvnw.cmd test por @Tag y jacoco:report
  Local-->>Tester: 100% pass en perfil test aislado (sin tocar backend/data)
  Tester->>Git: git commit -m "KAN-XX ..." && git push origin main
  Git->>CI: Dispara workflow ci-sqa.yml (branches-ignore gh-pages)

  par Validacion Backend y Frontend
    CI->>CI: Backend ejecuta @Tag unitaria, integracion, categoria y JaCoCo
    CI->>Py: Genera sqa-ci-metrics.json (con testcases_detail y lead_time_sec)
    CI->>CI: Frontend ejecuta npm ci, npm run build y lint diagnostico
  end

  CI->>JiraAPI: sync_jira_metrics.py consulta GET /rest/api/3/search/jql (KAN)
  JiraAPI-->>CI: Defectos KAN-24..67 + nuevos errores + PCR + Slippage
  CI->>DB: UPSERT con service_role (CI_Writer) en 6 tablas RLS
  CI->>Pages: Publica index.html + db-config.json (solo llave anon) + cache JSON
  Pages->>DB: fetch() solo SELECT en v_monitor_tiempo_real y v_trazabilidad_fallas_defectos
  CI->>Disc: Envia embed con Semaforo, Unit/Int/Cat, Pass Rate, JaCoCo y Lead Time
```

---

## 4. Diagrama 3 — Diagrama de Despliegue e Infraestructura Distribuida

```mermaid
flowchart LR
  subgraph WS["Estacion Local Windows 11 - Lideres del Equipo"]
    IDE["Antigravity IDE + MCP Client"]
    JDK["JDK + mvnw.cmd - byte-buddy-agent"]
    TWG_L["twg CLI v1.4.6"]
    REPO_L["Working Copy Git + backend/target/test-data"]
  end

  subgraph GH["GitHub Cloud - PanzerOg/Blog-Equipo-M6-PACS"]
    ACT["Runner ubuntu-latest - JDK 17 Temurin + Node 20 + Python 3"]
    ART["Artifacts - sqa-backend-reports y sqa-final-metrics"]
    PAGES["GitHub Pages CDN - Monitor Web gh-pages"]
  end

  subgraph ATL["Atlassian Cloud - sqa-team-m6.atlassian.net"]
    MCP_S["Endpoint MCP - mcp.atlassian.com/v2/mcp"]
    J_C["Jira Project KAN y REST API v3 + Confluence ASEGURAMIE"]
  end

  subgraph SUP["Supabase Cloud - PostgreSQL Administrado (Caja Negra)"]
    PG_DB["6 Tablas con RLS + 2 Vistas (v_monitor_tiempo_real y v_trazabilidad_fallas_defectos)"]
    PG_R["Rol CI_Writer: service_role (INSERT/UPSERT CI) | Rol Dashboard_Reader: anon (Solo SELECT)"]
  end

  subgraph COM["Comunicacion en Tiempo Real"]
    DIS_S["Discord Webhook API"]
  end

  IDE -- "HTTPS OAuth2" --> MCP_S
  TWG_L -- "GraphQL OAuth2" --> J_C
  MCP_S --> J_C
  REPO_L -- "git push HTTPS" --> ACT
  ACT --> ART
  ACT -- "GET /rest/api/3/search/jql" --> J_C
  ACT -- "UPSERT HTTPS service_role" --> PG_R
  PG_R --> PG_DB
  ACT -- "git push gh-pages (anon key)" --> PAGES
  PAGES -- "HTTPS Solo SELECT (RLS)" --> PG_DB
  ACT -- "HTTPS JSON POST" --> DIS_S
```

---

## 5. Diagrama 4 — Modelo de Clases de Gobernanza, Dato Estrella y Telemetría

```mermaid
classDiagram
  class GobernanzaAgentsMd {
    +String sistema = "The Blog"
    +String foco = "ISO/IEC 25010 Adecuacion Funcional"
    +prohibirLecturaEscrituraDatosProd()
    +exigirAislamientoTestProfileOTempDir()
    +exigirTrazabilidadKAN()
    +aplicarProtocoloAntiAlucinacion()
  }

  class SkillRol {
    +String nombre
    +String responsableHumano
    +String[] herramientasPermitidas
    +ejecutarFlujoGuiado()
    +generarTablaPertinenciaHumana()
  }

  class SuiteJUnit5 {
    +String nombreSuite
    +String tagPrincipal
    +String[] subTagsISO25010
    +int total
    +int passed
    +int failures
    +int errors
  }

  class ColectorMetricasCI {
    +int MAX_HISTORY_RUNS = 50
    +float MIN_LINE_COVERAGE = 30.0
    +parse_testsuite_xml()
    +collect_category_metrics()
    +collect_iso_breakdown()
    +collect_jacoco_metrics()
    +compute_lead_time_sec()
    +compute_quality_gate()
  }

  class QualityGate {
    <<enumeration>>
    VERDE
    AMARILLO
    ROJO
  }

  class AlmacenPostgreSQLRLS {
    +tabla ci_runs
    +tabla test_executions
    +tabla test_failures
    +tabla jacoco_coverage
    +tabla jira_issues
    +tabla quality_governance_snapshots
    +vista v_monitor_tiempo_real
    +vista v_trazabilidad_fallas_defectos
    +sync_jira_metrics()
    +push_to_database()
  }

  GobernanzaAgentsMd "1" *-- "4" SkillRol : "rige a"
  SkillRol ..> SuiteJUnit5 : "propone bajo arbitraje humano"
  SuiteJUnit5 "1..*" --> "1" ColectorMetricasCI : "alimenta Surefire XML y fallas"
  ColectorMetricasCI --> QualityGate : "calcula"
  ColectorMetricasCI --> AlmacenPostgreSQLRLS : "UPSERT via CI_Writer (service_role)"
```

---

## 6. Matriz de Articulación con los 6 Procesos de Gestión SQA (Sección 13)

| Proceso de Gestión (Sección 13) | Responsable Principal | Mecanismo Tecnológico y Agéntico (DevOp) | Evidencia Automática en Tiempo Real |
| :--- | :--- | :--- | :--- |
| **1. Planificación** | Gabriel López (*Líder General*) | `sqa-lider-general` + `sync_jira_metrics.py` + Atlassian MCP + Tablero `KAN` | Backlog `KAN` sincronizado en `jira_issues`, `PCR`, `Slippage` y metas SMART en `v_monitor_tiempo_real` |
| **2. Ejecución** | Todos los líderes (foco en *Tester*: Andrés Cardozo) | `sqa-tester-dinamico` + `backend/TESTING.md` + `ci-sqa.yml` ejecutando `@Tag("unitaria")`, `@Tag("integracion")`, `@Tag("categoria")` y build Vue | Registros en `test_executions`, fallas granulares en `test_failures` y reporte Surefire en GitHub Actions |
| **3. Dirección** | Gabriel López (*Líder General*) | Alertas inmediatas en **Discord** (`SQA CI/CD Bot` + `GitHub APP`), commits trazados `KAN-XX` y seguimiento Jira | Canal de Discord con Semáforo, conteo por `@Tag`, Lead Time y enlace directo al Monitor Web |
| **4. Monitoreo** | Gabriel López (*Líder General*, asistido por DevOp y Líder de Métricas) | `collect_ci_metrics.py` + `push_to_database.py` + PostgreSQL RLS (`Supabase`) + `gh-pages` | Vistas solo lectura `v_monitor_tiempo_real` y `v_trazabilidad_fallas_defectos` en `https://panzerog.github.io/Blog-Equipo-M6-PACS/` |
| **5. Control** | Gabriel López (*Líder General*, con soporte técnico DevOp) | Base de datos *"caja negra"* (RLS bloqueando `INSERT/UPDATE/DELETE` al equipo), `quality_gate` (`VERDE`/`AMARILLO`/`ROJO`) y Artifacts | Política RLS en las 6 tablas PostgreSQL, tabla de trazabilidad Fallas ↔ Defectos `KAN` y artefactos inmutables |
| **6. Evaluación** | Rebeca López (*Escriba-Auditora*, junto a métricas de Nahomi Abella) | `sqa-escriba-auditor` + `sqa-metricas-monitor` + `seed_fase1_governance.py` (`quality_governance_snapshots`) + JaCoCo XML/HTML | Comparativa contra Línea Base Fase 1 (`ICR 35.6%`, `DDA 24.6%`), cobertura JaCoCo y *Tasa de Rechazo de IA* almacenada en BD |

---

## 7. Registro de Decisiones Arquitectónicas (ADRs)

- **ADR-01 — Aislamiento estricto de persistencia JSON en pruebas (`@ActiveProfiles("test")` + `@TempDir`):** Como *The Blog* persiste entidades en `backend/data/*.json`, cualquier prueba sin redirección corrompería los datos base de producción. Se impuso `application-test.properties` hacia `./target/test-data/*.json` y se blindó en `AGENTS.md` y `TESTING.md`.
- **ADR-02 — Agente Java estático `byte-buddy-agent` en `backend/pom.xml`:** Mockito 5.17 intentó auto-adjuntarse dinámicamente sobre Windows y bloqueó Maven Surefire (`ACCESS_DENIED`). Se fijó `-javaagent` estático en `maven-surefire-plugin` junto con `useModulePath=false` y `@{argLine}` para compatibilidad con JaCoCo tanto local como en Linux CI.
- **ADR-03 — Limpieza de `target/jacoco.exec` antes de la suite completa:** Previene acumulación anómala de contadores entre corridas parciales por `@Tag`, garantizando cobertura limpia y determinista (`38.14%` líneas en `10a9335`).
- **ADR-04 — Integración inicial Google Sheets no destructiva (HISTÓRICO / DEPRECADA):** En la Fase 4 inicial se aislaron los datos CI en `Datos_CI_TiempoReal` y `MONITOR_DINAMICO_TIEMPO_REAL` para no alterar `Datos_Jira_Raw`. Por cumplimiento estricto de seguridad e integridad ISO/IEC 25010, esta vía quedó deprecada y sustituida por ADR-06.
- **ADR-05 — Prevención de bucles CI y runners Node 24:** Se configuró `branches-ignore: [ gh-pages ]` para evitar disparos recursivos al actualizar el dashboard estático y se migraron todas las acciones (`checkout@v5`, `setup-java@v5`, `setup-node@v5`, `upload-artifact@v6`, `download-artifact@v8`) logrando **0 advertencias de ejecución**.
- **ADR-06 — Migración de Excel/Sheets a PostgreSQL (Supabase) con RLS "Caja Negra" y Dato Estrella Fallas/Defectos:** Ningún integrante ni usuario externo debe poder alterar métricas históricas manualmente. Se desplegó el esquema relacional `database/schema_sqa_supabase.sql` (`ci_runs`, `test_executions`, `test_failures`, `jacoco_coverage`, `jira_issues`, `quality_governance_snapshots` y vistas solo lectura `v_monitor_tiempo_real` y `v_trazabilidad_fallas_defectos`) con RLS habilitado y revocación explícita de escritura para `anon`/`authenticated`. Solo el pipeline CI/CD (`service_role` / `CI_Writer`) inserta métricas, fallas granulares y sincronización Jira REST v3 (`PCR`, `Slippage` y defectos `KAN`), mientras el Monitor Web (`Dashboard_Reader`) consume vistas en modo estrictamente solo lectura.
