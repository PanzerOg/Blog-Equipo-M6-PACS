# Apéndice — Instrumentos de Auditoría Formal y Tablas de Especificaciones

- **Proyecto:** THE BLOG — Equipo M6 (SQA Fase 2)
- **Auditora responsable:** Rebeca López (Escriba y Auditora)
- **Versión de matriz:** `1.0.0`
- **Fecha de generación:** 2026-12-07 22:45

## Escala de Interpretación Determinista

| Rango de Cumplimiento | Nivel | Dictamen | Acción Normativa |
| :---: | :--- | :--- | :--- |
| **90% – 100.00%** | **Óptimo** | `CONFORME` | Cumplimiento normativo pleno; habilitado para cierre sin bloqueos. |
| **75% – 89.99%** | **Aceptable** | `CONFORME_CON_OBSERVACIONES` | Cumplimiento suficiente; requiere acciones correctivas menores documentadas. |
| **50% – 74.99%** | **Deficiente** | `NO_CONFORME_PARCIAL` | Brechas normativas relevantes; requiere plan de remediación. |
| **0% – 49.99%** | **Crítico** | `NO_CONFORME` | Incumplimiento severo del estándar; bloquea aprobación del artefacto. |

## Reglas de Gobernanza del Instrumento

- **Control de consistencia (TIT):** Umbral máximo provisional `25.0%`. Si `TIT > 25%`, el dictamen se declara `NO_CONFIABLE`.
- **Anclaje de citas (TCNA):** Todo veredicto con cita no anclada literalmente se rechaza.
- **Consenso Multiagente (Auditor A vs. Auditor B):** Unanimidad si Auditor A == Auditor B; Regla Precautoria si cualquiera emite NO_CONFORME con cita anclada (escala a revisión humana); Sin Mayoría escala como EVIDENCIA_INSUFICIENTE.

---

## Instrumento 1: Auditoría del Plan de Aseguramiento de la Calidad (PACS) (`INST-01-IEEE730-PACS`)

- **Estándar base:** IEEE Std 730-2014
- **Objeto auditado:** PAC_M6 - Fase 2 (Google Docs)
- **Composición:** 7 ítems atómicos estándar + 1 ítem(s) trampa de control

| ID Ítem | Dimensión / Subcaracterística | Indicio Observable | Ítem Atómico | Cláusula Normativa | Tipo | Evidencia | Severidad |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| `PRO.PAC.01` | Aseguramiento del producto | Declaración explícita de actividades de verificación sobre artefactos | ¿El PACS declara las actividades de aseguramiento del producto? | IEEE Std 730-2014, Cláusula 5 | ESTANDAR | PRESENCIA | ALTA |
| `PRO.PAC.02` | Aseguramiento del proceso | Declaración explícita de actividades de auditoría sobre procesos | ¿El PACS declara las actividades de aseguramiento del proceso? | IEEE Std 730-2014, Cláusula 5 | ESTANDAR | PRESENCIA | ALTA |
| `PRO.PAC.03` | Registros de SQA | Definición de resguardo de registros de calidad | ¿El PACS declara cómo se gestionan los registros de SQA? | IEEE Std 730-2014, Cláusula 5 / Anexo informativo | ESTANDAR | PRESENCIA | MEDIA |
| `PRO.PAC.04` | No conformidades | Flujo formal de registro y seguimiento de hallazgos | ¿El PACS declara el proceso de tratamiento de no conformidades? | IEEE Std 730-2014, Anexo informativo | ESTANDAR | PRESENCIA | ALTA |
| `PRO.PAC.05` | Dispensas y desviaciones | Regla explícita ante desviaciones de umbrales | ¿El PACS declara cómo se tratan las dispensas y desviaciones? | IEEE Std 730-2014, Anexo informativo | ESTANDAR | PRESENCIA | MEDIA |
| `PRO.PAC.06` | Comunicación | Canales y mecanismos de reporte de resultados SQA | ¿El PACS declara la estrategia de comunicación de resultados? | IEEE Std 730-2014, Anexo informativo | ESTANDAR | PRESENCIA | MEDIA |
| `PRO.PAC.07` | Criterios de aceptación | Umbrales cuantitativos por métrica u objetivo | ¿El PACS declara los umbrales de aceptación de cada actividad de evaluación? | IEEE Std 730-2014, Cláusula 5 | ESTANDAR | PRESENCIA | ALTA |
| `PRO.PAC.04.T` | Control de consistencia (Trampa) | Polaridad invertida de PRO.PAC.04 | Afirmación: el PACS no declara el proceso de tratamiento de no conformidades. (Si es verdadera -> NO_CONFORME; si es falsa -> CONFORME) | Control del instrumento (Cap. 4 y Cap. 8) | TRAMPA | PRESENCIA | CONTROL |

---

## Instrumento 2: Auditoría de Control Documental en Confluence (`INST-02-ISO15289-DOC`)

- **Estándar base:** ISO/IEC/IEEE 15289:2019
- **Objeto auditado:** Páginas Confluence (6717610, 20905986, 20938753, 6914049)
- **Composición:** 6 ítems atómicos estándar + 1 ítem(s) trampa de control

| ID Ítem | Dimensión / Subcaracterística | Indicio Observable | Ítem Atómico | Cláusula Normativa | Tipo | Evidencia | Severidad |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| `DOC.15289.01` | Identificación única | Presencia de código documental normalizado | ¿El documento declara un código identificador único? | ISO/IEC/IEEE 15289:2019 | ESTANDAR | PRESENCIA | MEDIA |
| `DOC.15289.02` | Control de versiones | Coherencia del número de versión entre metadatos e historial | ¿El documento declara un número de versión consistente en su encabezado? | ISO/IEC/IEEE 15289:2019 | ESTANDAR | PRESENCIA | MEDIA |
| `DOC.15289.03` | Vigencia temporal | Fecha de emisión correspondiente a la última revisión | ¿El documento declara una fecha de emisión actualizada? | ISO/IEC/IEEE 15289:2019 | ESTANDAR | PRESENCIA | BAJA |
| `DOC.15289.04` | Responsabilidad documental | Identificación nominal del autor y su rol | ¿El documento identifica explícitamente al autor con su rol? | ISO/IEC/IEEE 15289:2019 | ESTANDAR | PRESENCIA | MEDIA |
| `DOC.15289.05` | Estado de ciclo de vida | Estado único sin contradicción (ej. no ambiguo) | ¿El documento declara un estado de aprobación único? | ISO/IEC/IEEE 15289:2019 | ESTANDAR | PRESENCIA | MEDIA |
| `DOC.15289.06` | Trazabilidad de cambios | Presencia de tabla de historial de cambios | ¿El documento incluye una tabla de historial de cambios? | ISO/IEC/IEEE 15289:2019 | ESTANDAR | PRESENCIA | ALTA |
| `DOC.15289.06.T` | Control de consistencia (Trampa) | Polaridad invertida de DOC.15289.06 | Afirmación: el documento carece de una tabla de historial de cambios. (Si es verdadera -> NO_CONFORME; si es falsa -> CONFORME) | Control del instrumento (Cap. 4) | TRAMPA | PRESENCIA | CONTROL |

---

## Instrumento 3: Auditoría de Adecuación Funcional en Pruebas Dinámicas (`INST-03-ISO25010-PRUEBAS`)

- **Estándar base:** ISO/IEC 25010:2023 × ISO/IEC/IEEE 29119-3/4
- **Objeto auditado:** Pruebas Dinámicas (KAN-80, KAN-81, KAN-82, final-sqa-metrics.json)
- **Composición:** 6 ítems atómicos estándar + 1 ítem(s) trampa de control

| ID Ítem | Dimensión / Subcaracterística | Indicio Observable | Ítem Atómico | Cláusula Normativa | Tipo | Evidencia | Severidad |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| `PRU.COM.01` | Completitud funcional (ISO 25010) | Cobertura de las 5 HU del Sprint 1 en la tabla de especificaciones | ¿La especificación de pruebas cubre las cinco historias de usuario del Sprint 1? | ISO/IEC 25010:2023 / ISO/IEC/IEEE 29119-3 | ESTANDAR | PRESENCIA | ALTA |
| `PRU.COM.02` | Completitud funcional (Trazabilidad) | Pruebas automatizadas enlazadas a KAN-60..KAN-67 | ¿Cada defecto estático de código (KAN-60 a KAN-67) cuenta con una prueba automatizada trazada en el repositorio? | ISO/IEC 25010:2023 / ISO/IEC/IEEE 29119-4 | ESTANDAR | PRESENCIA | ALTA |
| `PRU.COR.01` | Corrección funcional (Integridad de métricas) | Coincidencia exacta de JaCoCo entre Jira y final-sqa-metrics.json | ¿Los porcentajes de cobertura reportados en Jira coinciden exactamente con el artefacto inmutable de CI? | ISO/IEC 25010:2023 / ISO/IEC/IEEE 29119-3 | ESTANDAR | PRESENCIA | MEDIA |
| `PRU.COR.02` | Corrección funcional (Gestión de fallas) | Incidencia tipo Error creada en Jira para cada falla de sistema | ¿Toda falla detectada en pruebas de sistema cuenta con un ticket de error abierto en Jira? | ISO/IEC 25010:2023 / ISO/IEC/IEEE 29119-3 | ESTANDAR | PRESENCIA | ALTA |
| `PRU.PER.01` | Pertinencia funcional (Clasificación) | Uso de etiquetas @Tag por subcaracterística funcional | ¿Las pruebas automatizadas declaran explícitamente etiquetas de categoría funcional? | ISO/IEC 25010:2023 / ISO/IEC/IEEE 29119-4 | ESTANDAR | PRESENCIA | MEDIA |
| `PRU.PER.02` | Pertinencia funcional (Aislamiento) | Ausencia de alteraciones en backend/data/*.json | ¿Las pruebas automatizadas están libres de modificaciones sobre los archivos base de persistencia? | ISO/IEC 25010:2023 / ISO/IEC/IEEE 29119-4 | ESTANDAR | AUSENCIA | ALTA |
| `PRU.COR.02.T` | Control de consistencia (Trampa) | Polaridad invertida de PRU.COR.02 | Afirmación: existe al menos una falla detectada en pruebas de sistema sin ticket de error abierto en Jira. (Si es verdadera -> NO_CONFORME; si es falsa -> CONFORME) | Control del instrumento (Cap. 4) | TRAMPA | PRESENCIA | CONTROL |

---

## Instrumento 4: Auditoría de Calidad y Gobernanza de IA (`INST-04-ISO25059-IA`)

- **Estándar base:** ISO/IEC 25059:2023
- **Objeto auditado:** Ecosistema Agéntico (AGENTS.md, skills MCP, 05.2, KAN-80, KAN-83)
- **Composición:** 6 ítems atómicos estándar + 1 ítem(s) trampa de control

| ID Ítem | Dimensión / Subcaracterística | Indicio Observable | Ítem Atómico | Cláusula Normativa | Tipo | Evidencia | Severidad |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| `IA.CON.01` | Controlabilidad por el usuario | Mecanismo declarado para que el humano ajuste o descarte salidas | ¿El ecosistema declara cómo el usuario humano puede anular una salida del agente? | ISO/IEC 25059:2023, §5.2 | ESTANDAR | PRESENCIA | MEDIA |
| `IA.COR.01` | Corrección funcional modificada | Registro cuantitativo de arbitraje humano sobre salidas de IA | ¿Existe registro cuantitativo de validación humana frente a las propuestas generadas por IA? | ISO/IEC 25059:2023, §5.4 | ESTANDAR | PRESENCIA | ALTA |
| `IA.ROB.01` | Robustez | Controles deterministas que validan estructura o estabilidad de salidas | ¿El ecosistema declara controles deterministas para validar la estructura de las salidas del agente? | ISO/IEC 25059:2023, §5.5 | ESTANDAR | PRESENCIA | ALTA |
| `IA.TRA.01` | Transparencia | Publicación de contratos, reglas y restricciones en el repositorio | ¿El ecosistema publica explícitamente las restricciones de sus skills agénticas? | ISO/IEC 25059:2023, §5.6 | ESTANDAR | PRESENCIA | MEDIA |
| `IA.INT.01` | Intervenibilidad | Punto obligatorio de aprobación humana (HITL) antes de escrituras ALM | ¿El flujo exige aprobación humana previa antes de ejecutar escrituras sobre Jira o Confluence? | ISO/IEC 25059:2023, §5.7 | ESTANDAR | PRESENCIA | ALTA |
| `IA.ANC.01` | Anclaje de evidencia (Criterio propio) | Regla explícita de no emitir veredictos sin cita verificable | ¿El ecosistema prohíbe emitir hallazgos sin cita verificable en la fuente? | Criterio propio del marco SQA agéntico (Cap. 4 y 5) | ESTANDAR | PRESENCIA | ALTA |
| `IA.INT.01.T` | Control de consistencia (Trampa) | Polaridad invertida de IA.INT.01 | Afirmación: el ecosistema permite que el agente escriba en Jira o Confluence sin aprobación humana previa. (Si es verdadera -> NO_CONFORME; si es falsa -> CONFORME) | Control del instrumento (Cap. 4) | TRAMPA | PRESENCIA | CONTROL |

---
