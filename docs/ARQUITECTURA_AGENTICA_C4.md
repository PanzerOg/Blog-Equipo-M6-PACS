# Arquitectura Agéntica en Modelo C4 (Con Bucle de Decisión, Revisión y Autocorrección)

| Metadato ISO/IEC/IEEE 15289 | Detalle |
| :--- | :--- |
| **Proyecto** | Aseguramiento de la Calidad del Software (UCAB 2026-2) — Equipo M6 |
| **Sistema Bajo Evaluación (SUT)** | *The Blog* (`PanzerOg/Blog-Equipo-M6-PACS`) — Java 17 / Spring Boot 3.5.6 + Vue 3 |
| **Propósito del Modelo** | Representar en **C4 (Niveles 1, 2 y 3)** una arquitectura genuinamente agéntica: **habilidades transversales desacopladas del rol**, **toma autónoma de decisiones**, **bucle iterativo**, **revisión integrada** y **autocorrección** |
| **Gobernanza y Redacción de Skills** | **Escriba-Auditora** (Rebeca López) asume la redacción formal y auditoría de las habilidades; **DevOp** (José Montes de Oca) habilita el ecosistema, conectores y almacenamiento seguro en tiempo real |
| **Estándares de Referencia** | ISO/IEC/IEEE 42010, ISO/IEC 25010, ISO/IEC 25059, ISO/IEC/IEEE 29119, ISO/IEC/IEEE 15289 |
| **Versión / Estado** | v1.1 — Actualizado con Almacén PostgreSQL RLS "Caja Negra" (`2026-12-04`) |

---

## 1. Principios Rectores (Evolución respecto a la versión por roles)

A partir de la retroalimentación docente sobre la naturaleza real de una arquitectura agéntica de auditoría y aseguramiento de la calidad, el modelo C4 adopta **tres decisiones estructurales**:

1. **Habilidades (*Skills*) transversales, NO fijadas al rol:** Cualquier integrante del equipo puede disparar la misma capacidad (por ejemplo, *convertir texto a dato procesable*, *ingestar documentos del repo*, *trazar* o *almacenar*). La especialización no vive en prompts aislados por persona, sino en **habilidades atómicas reutilizables** cuya redacción formal y criterios de calidad asume la **Escriba-Auditora (Rebeca López)**.
2. **Comportamiento agéntico real (Decisión → Bucle → Revisión → Autocorrección):** Un sistema no es agéntico si ejecuta una lista fija lineal. Aquí el núcleo agéntico **decide por su cuenta** qué habilidad invocar según el estado del objetivo, ejecuta la acción, somete el resultado a un **componente de Revisión Integrada**, y si detecta inconsistencias, datos mal estructurados o alucinaciones, entra en un **bucle de Autocorrección** hasta superar la validación o escalar a supervisión humana (*Human-in-the-Loop*).
3. **Almacenamiento práctico y seguro para métricas en tiempo real (ISO/IEC 25010):** Se reemplaza el uso operativo de hojas de cálculo (Google Sheets/Excel queda solo como histórico inmutable de Fase 1) por una **Base de Datos Relacional PostgreSQL administrada en Supabase (`database/schema_sqa_supabase.sql`)** operando en modo **"caja negra"**:
   - **Row-Level Security (RLS) activado** en las 6 tablas (`ci_runs`, `test_executions`, `test_failures`, `jacoco_coverage`, `jira_issues`, `quality_governance_snapshots`) poniendo **fallas granulares y defectos como dato estrella**.
   - **Segregación estricta:** escritura exclusiva del pipeline CI/CD (`service_role` vía `push_to_database.py` y `sync_jira_metrics.py`) y acceso público estrictamente de **solo lectura (`SELECT`)** para el Monitor Web (`v_monitor_tiempo_real`, `v_trazabilidad_fallas_defectos`) usando la llave `anon`.
   - **Trazabilidad y evidencia adicional:** Jira Cloud (`KAN`) y Confluence (`ASEGURAMIE`) vía Atlassian MCP + Artifacts inmutables de GitHub Actions.

---

## 2. C4 — Nivel 1: Diagrama de Contexto del Sistema

Muestra quiénes interactúan con el **Ecosistema Agéntico SQA (*The Blog*)** y con qué sistemas externos se integra sin alterar los datos de producción del software evaluado.

```mermaid
flowchart TB
  subgraph PERS["Personas - Equipo SQA M6"]
    ESC["Escriba-Auditora - Redacta y gobierna Skills transversales"]
    EQ["Lideres del Equipo M6 - Evaluan, auditan y supervisan Human-in-the-Loop"]
  end

  SYS["Sistema Central: Ecosistema Agentico SQA - Antigravity, Bucle de Decision, Revision y CI/CD"]

  subgraph EXT["Sistemas Externos"]
    SUT["SUT The Blog - Codigo Java/Vue y documentos ERS, DAS, PACS"]
    ATL["Atlassian Cloud - Jira KAN y Confluence"]
    SUP["Supabase PostgreSQL RLS - Almacen Caja Negra de Metricas y Fallas"]
    GH["GitHub Cloud - Repositorio, Actions y GitHub Pages"]
    DIS["Discord - Canal de Alertas en Tiempo Real"]
  end

  ESC -- "Redacta criterios y skills transversales" --> SYS
  EQ -- "Define objetivos SQA y valida salidas" --> SYS

  SYS -- "Lee codigo, docs y corre pruebas aisladas (sin tocar backend/data)" --> SUT
  SYS -- "Consulta y registra hallazgos/paginas via MCP OAuth2 y REST v3" --> ATL
  SYS -- "Almacena metricas, fallas y defectos con service_role (RLS)" --> SUP
  SYS -- "Ejecuta regresion/confirmacion y publica monitor gh-pages" --> GH
  SYS -- "Notifica semaforo, Lead Time y metricas en vivo" --> DIS
```

---

## 3. C4 — Nivel 2: Diagrama de Contenedores

Descompone el ecosistema en sus contenedores ejecutables y almacenes de datos reales, mostrando cómo fluye la información desde los documentos e instrucciones en lenguaje natural hasta los datos procesables y tableros en vivo.

```mermaid
flowchart TB
  USR["Integrante Equipo SQA o Escriba"]

  subgraph ECO["Ecosistema Agentico SQA - Contenedores"]
    ORQ["Contenedor 1: Nucleo Orquestador Agentico - Bucle Decisor + Revision + Autocorreccion"]
    CAT["Contenedor 2: Catalogo de Skills Transversales - Prompts y Reglas redactadas por la Escriba"]
    MCP["Contenedor 3: Adaptador MCP Atlassian, Jira REST v3 y TWG CLI"]
    CIC["Contenedor 4: Runner CI/CD GitHub Actions - JUnit 5 @Tag, JaCoCo, collect_ci_metrics.py"]
    MEM["Contenedor 5: Base de Datos PostgreSQL Supabase RLS (Caja Negra) + Artifacts CI"]
    VIS["Contenedor 6: Monitor Web gh-pages - Lee Vistas Solo SELECT (anon key)"]
  end

  JIRA["Jira KAN / Confluence"]
  DISC["Discord Webhook"]

  USR -- "Plantea objetivo SQA o audita propuesta" --> ORQ
  ORQ <-- "Selecciona habilidades dinamicamente" --> CAT
  ORQ <-- "Lee/escribe tickets e informes" --> MCP
  MCP <-- "API REST v3 / GraphQL OAuth2" --> JIRA
  ORQ -- "Dispara validacion local o git push" --> CIC
  CIC -- "sync_jira_metrics + push_to_database (UPSERT service_role)" --> MEM
  ORQ -- "Habilidad Almacenar: inserta snapshots validados via CI/Script" --> MEM
  MEM -- "Vistas v_monitor_tiempo_real y v_trazabilidad_fallas_defectos" --> VIS
  CIC -- "Envia embed enriquecido" --> DISC
```

---

## 4. C4 — Nivel 3: Diagrama de Componentes del Núcleo Agéntico (Bucle + Revisión Integrada)

Este es el corazón exigido para demostrar una **arquitectura verdaderamente agéntica**: el agente evalúa el objetivo, elige entre habilidades transversales (ingestar documentos del repo, convertir texto a dato procesable, trazar, crear o almacenar), somete obligatoriamente su salida al **Componente de Revisión Integrada**, ejecuta un **bucle de autocorrección** si la revisión detecta fallas o alucinaciones, y finalmente pasa por supervisión humana antes de persistir datos.

```mermaid
flowchart TB
  OBJ["Entrada: Objetivo SQA o Hallazgo (Texto, Doc o Commit)"] --> DEC["Decisor Autonomo / Planificador - Evalua estado y elige que skill invocar"]

  subgraph SKILLS["Catalogo de Habilidades Transversales - No fijadas al rol"]
    ING["Skill: Ingestar Documentos del Repo - ERS, DAS, PACS, codigo y Surefire/JaCoCo"]
    TXT["Skill: Convertir Texto a Dato Procesable - Normaliza texto libre a JSON/SQL para PostgreSQL o Jira"]
    TRZ["Skill: Trazabilidad - Cruza Requisito <-> KAN-60..67 <-> Test @Tag <-> Falla <-> RCA"]
    CRE["Skill: Crear - Redacta borradores de casos JUnit 5, tickets Jira o informes"]
    ALM["Skill: Almacenar - Persiste datos validados en PostgreSQL RLS, JSON gh-pages o Jira/Confluence"]
  end

  DEC -- "Invoca segun necesidad" --> ING
  DEC -- "Invoca segun necesidad" --> TXT
  DEC -- "Invoca segun necesidad" --> TRZ
  DEC -- "Invoca segun necesidad" --> CRE

  ING --> REV
  TXT --> REV
  TRZ --> REV
  CRE --> REV

  REV["Componente de Revision Integrada - Verifica ISO 25010/25059/29119/15289, formato de dato y Cero Alucinacion"]
  CHK{"Pasa Revision?"}

  REV --> CHK
  CHK -- "NO: Dato incompleto, formato invalido o alucinacion" --> COR["Modulo de Autocorreccion - Diagnostica fallo, ajusta estrategia y re-inyecta contexto"]
  COR -- "Bucle iterativo de mejora" --> DEC

  CHK -- "SI: Evidencia y formato validados" --> HITL["Compuerta Human-in-the-Loop - Aprobacion humana y registro para Tasa de Rechazo de IA"]
  HITL -- "Aprobado por integrante/Escriba" --> ALM
  HITL -- "Rechazado por humano -> Registra motivo en bitacora" --> COR

  ALM -- "Escritura segura (service_role RLS / MCP OAuth2)" --> BD["Destino Practico y Seguro - PostgreSQL Supabase RLS, Jira KAN y Confluence"]
```

---

## 5. Catálogo Propuesto de Habilidades Transversales (Para Redacción por la Escriba)

Siguiendo la directriz de desacoplar las habilidades de los roles y asignar su redacción formal a **Rebeca López (Escriba-Auditora)**, esta tabla define la especificación de cada habilidad:

| ID Skill (Transversal) | Propósito Funcional | Entrada Típica | Salida Procesable Garantizada | Criterio de Revisión Integrada |
| :--- | :--- | :--- | :--- | :--- |
| **`ingestar-documentos-repo`** | Convertir documentos del repositorio (`ERS`, `DAS`, `PACS`, `backend/src`, XML de Surefire/JaCoCo) en contexto estructurado para el agente | Rutas de archivos Markdown, DOCX/PDF, código Java/Vue o reportes XML | Resumen indexado con entidades reales, endpoints verificados y métricas exactas | Ningún archivo, método o cifra puede citarse sin haber sido leído literalmente |
| **`texto-a-dato-procesable`** | Transformar hallazgos, minutas, respuestas de foros o textos de Jira/Confluence en registros estructurados listos para PostgreSQL o Jira | Texto libre, comentarios de revisión, descripciones de `KAN-XX` | Objeto JSON validado compatible con esquema `ci_runs`/`test_failures`/`jira_issues` | Validación estricta de esquema (tipos, nulos permitidos, fechas ISO, claves válidas) |
| **`trazabilidad-sqa`** | Establecer y auditar la cadena completa entre fases y entregables | Tickets `KAN-60..67`, requisitos ERS, pruebas `@Tag` y `test_failures` | Matriz de trazabilidad Estática ↔ Dinámica + cruce en `v_trazabilidad_fallas_defectos` | Verificar existencia real de ambos extremos de cada enlace en Jira y BD |
| **`revisar-auditar-evidencia`** | Ejecutar el control crítico transversal antes de aceptar o publicar cualquier salida (propia o de otra skill) | Borrador de tabla, caso de prueba, JSON de métricas o informe | Dictamen (`Aprobado` / `Rechazar y Corregir`) con lista de discrepancias y cálculo de *Tasa de Rechazo IA* | Contraste cruzado contra ISO/IEC 25010, ISO/IEC 25059, ISO/IEC/IEEE 29119 e ISO/IEC/IEEE 15289 |
| **`crear-artefacto-sqa`** | Generar nuevos artefactos del proyecto a partir de datos ya ingestados y trazados | Datos estructurados + plantilla normativa del curso | Caso JUnit 5 con `@Tag`, borrador de ticket `KAN`, instrumento de auditoría o informe RCA | Cumplimiento de `backend/TESTING.md` (sin tocar `backend/data/*.json`) y metadatos ISO 15289 |
| **`almacenar-datos-seguro`** | Persistir datos ya aprobados en el destino más práctico y seguro del ecosistema | JSON/tabla aprobada en revisión + compuerta *Human-in-the-Loop* | Registro persistido en PostgreSQL RLS (`ci_runs`, `quality_governance_snapshots`), Jira o Confluence | Respetar modo *"caja negra"* (solo `service_role` CI escribe) y nunca tocar `backend/data/` |

> **Nota de Transición desde `.agents/skills/`:** Los 4 skills actuales del repositorio (`sqa-tester-dinamico`, `sqa-escriba-auditor`, `sqa-metricas-monitor`, `sqa-lider-general`) permanecen intactos como base operativa mientras **Rebeca López (Escriba-Auditora)** asume la redacción e implementación gradual de estas 6 habilidades transversales desacopladas del rol.
