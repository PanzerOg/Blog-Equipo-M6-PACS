-- =============================================================================
-- SQA Equipo M6 (The Blog) — Esquema Relacional PostgreSQL / Supabase ("Caja Negra")
-- Estándares: ISO/IEC 25010 (Seguridad e Integridad) + ISO/IEC/IEEE 29119
-- Entidades centrales ("dato estrella"): test_failures y jira_issues
-- =============================================================================

-- 1. Corridas del Pipeline CI/CD
CREATE TABLE IF NOT EXISTS public.ci_runs (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id TEXT NOT NULL UNIQUE,
    run_number INTEGER,
    timestamp_utc TIMESTAMPTZ NOT NULL,
    started_at_utc TIMESTAMPTZ,
    lead_time_sec INTEGER,
    repository TEXT NOT NULL DEFAULT 'PanzerOg/Blog-Equipo-M6-PACS',
    branch TEXT NOT NULL DEFAULT 'main',
    commit_sha TEXT,
    commit_short TEXT,
    commit_message TEXT,
    actor TEXT,
    run_url TEXT,
    backend_status TEXT NOT NULL DEFAULT 'unknown',
    frontend_status TEXT NOT NULL DEFAULT 'unknown',
    tests_total INTEGER NOT NULL DEFAULT 0,
    tests_passed INTEGER NOT NULL DEFAULT 0,
    tests_failures INTEGER NOT NULL DEFAULT 0,
    tests_errors INTEGER NOT NULL DEFAULT 0,
    tests_skipped INTEGER NOT NULL DEFAULT 0,
    pass_rate_pct NUMERIC(5, 2) NOT NULL DEFAULT 0.00,
    unitaria_total INTEGER NOT NULL DEFAULT 0,
    unitaria_passed INTEGER NOT NULL DEFAULT 0,
    integracion_total INTEGER NOT NULL DEFAULT 0,
    integracion_passed INTEGER NOT NULL DEFAULT 0,
    categoria_total INTEGER NOT NULL DEFAULT 0,
    categoria_passed INTEGER NOT NULL DEFAULT 0,
    completitud_total INTEGER NOT NULL DEFAULT 0,
    completitud_passed INTEGER NOT NULL DEFAULT 0,
    correccion_total INTEGER NOT NULL DEFAULT 0,
    correccion_passed INTEGER NOT NULL DEFAULT 0,
    pertinencia_total INTEGER NOT NULL DEFAULT 0,
    pertinencia_passed INTEGER NOT NULL DEFAULT 0,
    quality_gate TEXT NOT NULL CHECK (quality_gate IN ('VERDE', 'AMARILLO', 'ROJO')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_ci_runs_timestamp ON public.ci_runs (timestamp_utc DESC);

-- 2. Ejecuciones por Suite JUnit 5
CREATE TABLE IF NOT EXISTS public.test_executions (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES public.ci_runs(run_id) ON DELETE CASCADE,
    suite_name TEXT NOT NULL,
    category TEXT NOT NULL,
    tests_total INTEGER NOT NULL DEFAULT 0,
    tests_passed INTEGER NOT NULL DEFAULT 0,
    tests_failures INTEGER NOT NULL DEFAULT 0,
    tests_errors INTEGER NOT NULL DEFAULT 0,
    tests_skipped INTEGER NOT NULL DEFAULT 0,
    duration_sec NUMERIC(10, 3) NOT NULL DEFAULT 0.000,
    executed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (run_id, suite_name)
);

-- 3. Fallas Granulares de Pruebas (Dato Estrella #1 para RCA)
CREATE TABLE IF NOT EXISTS public.test_failures (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES public.ci_runs(run_id) ON DELETE CASCADE,
    suite_name TEXT NOT NULL,
    classname TEXT,
    testcase_name TEXT NOT NULL,
    category TEXT,
    iso_subcharacteristic TEXT,
    failure_kind TEXT NOT NULL CHECK (failure_kind IN ('failure', 'error')),
    failure_type TEXT,
    failure_message TEXT,
    stack_trace TEXT,
    duration_sec NUMERIC(10, 3) DEFAULT 0.000,
    jira_issue_key TEXT,
    detected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (run_id, suite_name, testcase_name)
);

CREATE INDEX IF NOT EXISTS idx_test_failures_jira_key ON public.test_failures (jira_issue_key);
CREATE INDEX IF NOT EXISTS idx_test_failures_detected ON public.test_failures (detected_at DESC);

-- 4. Cobertura de Código JaCoCo por Corrida
CREATE TABLE IF NOT EXISTS public.jacoco_coverage (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id TEXT NOT NULL UNIQUE REFERENCES public.ci_runs(run_id) ON DELETE CASCADE,
    line_covered INTEGER NOT NULL DEFAULT 0,
    line_missed INTEGER NOT NULL DEFAULT 0,
    line_pct NUMERIC(5, 2),
    branch_covered INTEGER NOT NULL DEFAULT 0,
    branch_missed INTEGER NOT NULL DEFAULT 0,
    branch_pct NUMERIC(5, 2),
    instruction_covered INTEGER NOT NULL DEFAULT 0,
    instruction_missed INTEGER NOT NULL DEFAULT 0,
    instruction_pct NUMERIC(5, 2),
    method_covered INTEGER NOT NULL DEFAULT 0,
    method_missed INTEGER NOT NULL DEFAULT 0,
    method_pct NUMERIC(5, 2),
    class_covered INTEGER NOT NULL DEFAULT 0,
    class_missed INTEGER NOT NULL DEFAULT 0,
    class_pct NUMERIC(5, 2),
    measured_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 5. Incidencias y Defectos de Jira KAN (Dato Estrella #2 para PCR y Slippage)
CREATE TABLE IF NOT EXISTS public.jira_issues (
    issue_key TEXT PRIMARY KEY,
    summary TEXT NOT NULL,
    issue_type TEXT NOT NULL,
    status_name TEXT NOT NULL,
    status_category TEXT NOT NULL,
    priority_name TEXT,
    assignee_name TEXT,
    labels JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at_jira TIMESTAMPTZ,
    updated_at_jira TIMESTAMPTZ,
    planned_due_date DATE,
    actual_resolved_date DATE,
    slippage_days NUMERIC(8, 2),
    is_defect BOOLEAN NOT NULL DEFAULT FALSE,
    is_done BOOLEAN NOT NULL DEFAULT FALSE,
    phase_label TEXT,
    synced_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_jira_issues_defect ON public.jira_issues (is_defect, is_done);

-- 6. Instantáneas de Gobernanza SQA (Línea Base Fase 1, Snapshots Jira y Tasa de Rechazo de IA)
CREATE TABLE IF NOT EXISTS public.quality_governance_snapshots (
    snapshot_key TEXT PRIMARY KEY,
    phase TEXT NOT NULL,
    description TEXT,
    icr_pct NUMERIC(5, 2),
    dda_pct NUMERIC(5, 2),
    cie_pct NUMERIC(5, 2),
    tdt_pct NUMERIC(5, 2),
    ere_pct NUMERIC(5, 2),
    pcr_pct NUMERIC(5, 2),
    avg_slippage_days NUMERIC(8, 2),
    defects_static_count INTEGER DEFAULT 0,
    defects_dynamic_count INTEGER DEFAULT 0,
    defects_open_count INTEGER DEFAULT 0,
    ai_proposals_total INTEGER DEFAULT 0,
    ai_accepted_count INTEGER DEFAULT 0,
    ai_adjusted_count INTEGER DEFAULT 0,
    ai_rejected_count INTEGER DEFAULT 0,
    ai_rejection_rate_pct NUMERIC(5, 2),
    notes TEXT,
    captured_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 7. Resultados de Super Auditoria Multiagente por Estandar (SQA-R-09 / KAN-83)
CREATE TABLE IF NOT EXISTS public.multiagent_audit_results (
    instrument_code TEXT PRIMARY KEY,
    audit_doc_code TEXT NOT NULL DEFAULT 'SQA-R-09',
    jira_issue_key TEXT NOT NULL DEFAULT 'KAN-83',
    standard_name TEXT NOT NULL,
    items_passed INTEGER NOT NULL DEFAULT 0,
    items_total INTEGER NOT NULL DEFAULT 0,
    compliance_pct NUMERIC(5, 2) NOT NULL DEFAULT 0.00,
    compliance_level TEXT NOT NULL,
    verdict TEXT NOT NULL,
    icm_pct NUMERIC(5, 2) NOT NULL DEFAULT 0.00,
    kappa_cohen NUMERIC(5, 3),
    tit_pct NUMERIC(5, 2) NOT NULL DEFAULT 0.00,
    trap_items_count INTEGER NOT NULL DEFAULT 0,
    teh_pct NUMERIC(5, 2) NOT NULL DEFAULT 0.00,
    escalated_count INTEGER NOT NULL DEFAULT 0,
    auditor_a TEXT NOT NULL DEFAULT 'Gemini 4 Neon',
    auditor_b TEXT NOT NULL DEFAULT 'Claude Opus 5.5',
    hitl_auditor TEXT NOT NULL DEFAULT 'Rebeca López (Escriba y Auditora)',
    executed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- =============================================================================
-- VISTAS DE SOLO LECTURA PARA MONITOR WEB Y AUDITORÍA (security_invoker = true)
-- =============================================================================

CREATE OR REPLACE VIEW public.v_monitor_tiempo_real
WITH (security_invoker = true) AS
SELECT
    cr.run_id,
    cr.run_number,
    cr.timestamp_utc,
    cr.started_at_utc,
    cr.lead_time_sec,
    cr.repository,
    cr.branch,
    cr.commit_sha,
    cr.commit_short,
    cr.commit_message,
    cr.actor,
    cr.run_url,
    cr.backend_status,
    cr.frontend_status,
    cr.tests_total,
    cr.tests_passed,
    cr.tests_failures,
    cr.tests_errors,
    cr.tests_skipped,
    cr.pass_rate_pct,
    cr.unitaria_total,
    cr.unitaria_passed,
    cr.integracion_total,
    cr.integracion_passed,
    cr.categoria_total,
    cr.categoria_passed,
    cr.completitud_total,
    cr.completitud_passed,
    cr.correccion_total,
    cr.correccion_passed,
    cr.pertinencia_total,
    cr.pertinencia_passed,
    cr.quality_gate,
    jc.line_pct AS line_coverage_pct,
    jc.branch_pct AS branch_coverage_pct,
    jc.instruction_pct AS instruction_coverage_pct,
    jc.method_pct AS method_coverage_pct,
    jc.class_pct AS class_coverage_pct,
    (SELECT COUNT(*)::INTEGER FROM public.test_failures tf WHERE tf.run_id = cr.run_id) AS active_failures_count,
    (SELECT ROUND(
        CASE WHEN COUNT(*) FILTER (WHERE NOT is_defect) > 0
             THEN (COUNT(*) FILTER (WHERE NOT is_defect AND is_done)::NUMERIC
                   / COUNT(*) FILTER (WHERE NOT is_defect)::NUMERIC) * 100
             ELSE NULL END, 2)
     FROM public.jira_issues) AS jira_pcr_pct,
    (SELECT ROUND(AVG(slippage_days), 2) FROM public.jira_issues WHERE slippage_days IS NOT NULL) AS jira_avg_slippage_days,
    (SELECT COUNT(*)::INTEGER FROM public.jira_issues WHERE is_defect AND NOT is_done) AS jira_defects_open_count,
    (SELECT COUNT(*)::INTEGER FROM public.jira_issues WHERE is_defect) AS jira_defects_total_count
FROM public.ci_runs cr
LEFT JOIN public.jacoco_coverage jc ON jc.run_id = cr.run_id;

CREATE OR REPLACE VIEW public.v_trazabilidad_fallas_defectos
WITH (security_invoker = true) AS
SELECT
    tf.id AS failure_id,
    tf.run_id,
    cr.commit_short,
    cr.branch,
    cr.quality_gate,
    tf.suite_name,
    tf.classname,
    tf.testcase_name,
    tf.category,
    tf.iso_subcharacteristic,
    tf.failure_kind,
    tf.failure_type,
    tf.failure_message,
    tf.stack_trace,
    tf.jira_issue_key,
    ji.summary AS jira_summary,
    ji.status_name AS jira_status,
    ji.priority_name AS jira_priority,
    ji.assignee_name AS jira_assignee,
    ji.is_done AS jira_is_done,
    ji.labels AS jira_labels,
    tf.detected_at
FROM public.test_failures tf
INNER JOIN public.ci_runs cr ON cr.run_id = tf.run_id
LEFT JOIN public.jira_issues ji ON ji.issue_key = tf.jira_issue_key;

-- =============================================================================
-- SEGURIDAD "CAJA NEGRA": ROW-LEVEL SECURITY (RLS) + SOLO LECTURA PARA ANON
-- =============================================================================

ALTER TABLE public.ci_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.test_executions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.test_failures ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.jacoco_coverage ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.jira_issues ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.quality_governance_snapshots ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.multiagent_audit_results ENABLE ROW LEVEL SECURITY;

-- Revocar cualquier permiso de escritura/alteración al lector público y usuarios autenticados
GRANT USAGE ON SCHEMA public TO anon, authenticated;
REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON ALL TABLES IN SCHEMA public FROM anon, authenticated;
GRANT SELECT ON
    public.ci_runs,
    public.test_executions,
    public.test_failures,
    public.jacoco_coverage,
    public.jira_issues,
    public.quality_governance_snapshots,
    public.multiagent_audit_results,
    public.v_monitor_tiempo_real,
    public.v_trazabilidad_fallas_defectos
TO anon, authenticated;

-- Políticas explícitas exclusivamente de lectura (SELECT); cero políticas de escritura para anon/authenticated
DROP POLICY IF EXISTS "Lectura publica solo SELECT ci_runs" ON public.ci_runs;
CREATE POLICY "Lectura publica solo SELECT ci_runs"
    ON public.ci_runs FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "Lectura publica solo SELECT test_executions" ON public.test_executions;
CREATE POLICY "Lectura publica solo SELECT test_executions"
    ON public.test_executions FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "Lectura publica solo SELECT test_failures" ON public.test_failures;
CREATE POLICY "Lectura publica solo SELECT test_failures"
    ON public.test_failures FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "Lectura publica solo SELECT jacoco_coverage" ON public.jacoco_coverage;
CREATE POLICY "Lectura publica solo SELECT jacoco_coverage"
    ON public.jacoco_coverage FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "Lectura publica solo SELECT jira_issues" ON public.jira_issues;
CREATE POLICY "Lectura publica solo SELECT jira_issues"
    ON public.jira_issues FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "Lectura publica solo SELECT quality_governance_snapshots" ON public.quality_governance_snapshots;
CREATE POLICY "Lectura publica solo SELECT quality_governance_snapshots"
    ON public.quality_governance_snapshots FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "Lectura publica solo SELECT multiagent_audit_results" ON public.multiagent_audit_results;
CREATE POLICY "Lectura publica solo SELECT multiagent_audit_results"
    ON public.multiagent_audit_results FOR SELECT TO anon, authenticated USING (true);

-- =============================================================================
-- OPCIONAL (Para despliegue alternativo en PostgreSQL puro / Neon fuera de Supabase):
-- En Supabase el rol `service_role` ya posee bypass de RLS para el pipeline CI/CD.
-- En PostgreSQL puro/Neon, crear un rol dedicado de escritura exclusiva para CI:
--   CREATE ROLE sqa_ci_writer WITH LOGIN PASSWORD '<SECRETO_CI>';
--   GRANT USAGE ON SCHEMA public TO sqa_ci_writer;
--   GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO sqa_ci_writer;
--   GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO sqa_ci_writer;
-- =============================================================================
