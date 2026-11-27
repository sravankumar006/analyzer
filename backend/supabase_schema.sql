-- ==============================================================================
-- CAT Intelligence — Production Database Schema for Supabase (PostgreSQL 15+)
-- Run this script in the Supabase Dashboard -> SQL Editor
-- ==============================================================================

-- 1. Enable Required Extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ==============================================================================
-- 2. User Profiles (Synced with Supabase Auth)
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'student' CHECK (role IN ('student', 'contributor', 'expert', 'admin')),
    target_cat_year INT NOT NULL DEFAULT 2027,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Automated trigger to create public.profiles entry whenever a user signs up via Supabase Auth
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS trigger AS $$
BEGIN
  INSERT INTO public.profiles (id, email, display_name, role)
  VALUES (
    new.id,
    new.email,
    COALESCE(new.raw_user_meta_data->>'display_name', split_part(new.email, '@', 1)),
    COALESCE(new.raw_user_meta_data->>'role', 'student')
  );
  RETURN new;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
  AFTER INSERT ON auth.users
  FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- ==============================================================================
-- 3. Exam Source Papers & Processing Jobs
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.exam_papers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    uploaded_by UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    year INT NOT NULL CHECK (year BETWEEN 1990 AND 2030),
    slot TEXT CHECK (slot IN ('Slot 1', 'Slot 2', 'Slot 3', 'Model Paper', 'Custom')),
    storage_path TEXT NOT NULL,
    file_hash TEXT NOT NULL UNIQUE,
    file_size_bytes BIGINT NOT NULL,
    total_pages INT NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'uploaded' CHECK (status IN ('uploaded', 'processing', 'extracted', 'partially_verified', 'verified', 'failed')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.paper_processing_jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    paper_id UUID NOT NULL REFERENCES public.exam_papers(id) ON DELETE CASCADE,
    job_status TEXT NOT NULL DEFAULT 'pending' CHECK (job_status IN ('pending', 'extracting_digital', 'running_ocr', 'segmenting', 'completed', 'failed')),
    current_step TEXT,
    progress_percentage INT NOT NULL DEFAULT 0 CHECK (progress_percentage BETWEEN 0 AND 100),
    pages_processed INT NOT NULL DEFAULT 0,
    error_log JSONB NOT NULL DEFAULT '[]'::jsonb,
    started_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS public.extraction_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_id UUID NOT NULL REFERENCES public.paper_processing_jobs(id) ON DELETE CASCADE,
    paper_id UUID NOT NULL REFERENCES public.exam_papers(id) ON DELETE CASCADE,
    page_number INT NOT NULL,
    element_type TEXT NOT NULL CHECK (element_type IN ('header', 'rc_passage', 'dilr_set', 'question_stem', 'option', 'tita_box', 'answer_key_table')),
    raw_text TEXT NOT NULL,
    bounding_box JSONB NOT NULL, -- [x0, y0, x1, y1] normalized coordinates
    font_metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    confidence_score FLOAT NOT NULL DEFAULT 1.0 CHECK (confidence_score BETWEEN 0.0 AND 1.0),
    is_uncertain BOOLEAN NOT NULL DEFAULT FALSE,
    uncertainty_reason TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ==============================================================================
-- 4. Exam Sections, RC Passages, and DILR Sets
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.sections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    paper_id UUID NOT NULL REFERENCES public.exam_papers(id) ON DELETE CASCADE,
    section_type TEXT NOT NULL CHECK (section_type IN ('VARC', 'DILR', 'QA')),
    display_order INT NOT NULL DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(paper_id, section_type)
);

CREATE TABLE IF NOT EXISTS public.rc_passages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    section_id UUID NOT NULL REFERENCES public.sections(id) ON DELETE CASCADE,
    title TEXT,
    raw_text TEXT NOT NULL,
    paragraphs JSONB NOT NULL DEFAULT '[]'::jsonb,
    word_count INT NOT NULL DEFAULT 0,
    genre_domain TEXT,
    source_attribution TEXT,
    content_state TEXT NOT NULL DEFAULT 'raw_extracted' CHECK (content_state IN ('raw_extracted', 'user_corrected', 'expert_verified')),
    page_start INT,
    page_end INT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.dilr_sets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    section_id UUID NOT NULL REFERENCES public.sections(id) ON DELETE CASCADE,
    context_text TEXT NOT NULL,
    tables_data JSONB NOT NULL DEFAULT '[]'::jsonb,
    image_assets JSONB NOT NULL DEFAULT '[]'::jsonb,
    set_type TEXT CHECK (set_type IN ('Arrangement', 'Matrix', 'Games & Tournaments', 'Charts & Graphs', 'Venn Diagram')),
    content_state TEXT NOT NULL DEFAULT 'raw_extracted' CHECK (content_state IN ('raw_extracted', 'user_corrected', 'expert_verified')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ==============================================================================
-- 5. Questions, Answer Keys & Audit Trail
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.questions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    section_id UUID NOT NULL REFERENCES public.sections(id) ON DELETE CASCADE,
    passage_id UUID REFERENCES public.rc_passages(id) ON DELETE SET NULL,
    dilr_set_id UUID REFERENCES public.dilr_sets(id) ON DELETE SET NULL,
    question_number INT NOT NULL,
    question_type TEXT NOT NULL CHECK (question_type IN (
        'rc_mcq', 'para_jumble', 'para_summary', 'odd_one_out', 'sentence_placement',
        'dilr_mcq', 'dilr_tita', 'qa_mcq', 'qa_tita'
    )),
    prompt TEXT NOT NULL,
    options JSONB,
    is_tita BOOLEAN NOT NULL DEFAULT FALSE,
    content_state TEXT NOT NULL DEFAULT 'raw_extracted' CHECK (content_state IN ('raw_extracted', 'user_corrected', 'expert_verified')),
    extraction_confidence FLOAT NOT NULL DEFAULT 1.0,
    source_page INT,
    bounding_box JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(section_id, question_number)
);

CREATE TABLE IF NOT EXISTS public.answer_key_sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    question_id UUID NOT NULL REFERENCES public.questions(id) ON DELETE CASCADE,
    correct_answer TEXT NOT NULL,
    source_type TEXT NOT NULL CHECK (source_type IN ('official_convenor', 'coaching_consensus', 'unverified_draft', 'ai_derived')),
    source_document_url TEXT,
    verified_by UUID REFERENCES public.profiles(id) ON DELETE SET NULL,
    verification_notes TEXT,
    verified_at TIMESTAMPTZ,
    is_active_key BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.question_revisions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    question_id UUID NOT NULL REFERENCES public.questions(id) ON DELETE CASCADE,
    revised_by UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    revision_number INT NOT NULL,
    previous_state JSONB NOT NULL,
    new_state JSONB NOT NULL,
    change_reason TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(question_id, revision_number)
);

-- ==============================================================================
-- 6. AI Explanations (5 Pillars)
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.ai_explanations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    question_id UUID NOT NULL REFERENCES public.questions(id) ON DELETE CASCADE,
    derived_answer TEXT NOT NULL,
    is_answer_official BOOLEAN NOT NULL DEFAULT FALSE,
    recognition_trick TEXT NOT NULL,
    solving_strategy TEXT NOT NULL,
    time_saver TEXT NOT NULL,
    common_traps JSONB NOT NULL DEFAULT '[]'::jsonb,
    strategy_limitations TEXT NOT NULL,
    passage_citations JSONB NOT NULL DEFAULT '[]'::jsonb,
    evidence_grounding_score FLOAT NOT NULL DEFAULT 1.0 CHECK (evidence_grounding_score BETWEEN 0.0 AND 1.0),
    option_breakdowns JSONB NOT NULL DEFAULT '{}'::jsonb,
    model_identifier TEXT NOT NULL,
    prompt_template_version TEXT NOT NULL,
    temperature_used FLOAT NOT NULL DEFAULT 0.0,
    is_expert_approved BOOLEAN NOT NULL DEFAULT FALSE,
    approved_by UUID REFERENCES public.profiles(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ==============================================================================
-- 7. Persistent Strategy Bank & Mastery Tracking
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.strategies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL UNIQUE,
    section TEXT NOT NULL CHECK (section IN ('VARC', 'DILR', 'QA')),
    question_type TEXT NOT NULL,
    when_to_use TEXT NOT NULL,
    steps JSONB NOT NULL DEFAULT '[]'::jsonb,
    worked_example JSONB NOT NULL DEFAULT '{}'::jsonb,
    time_saving_benefit TEXT NOT NULL,
    limitations TEXT NOT NULL,
    is_system_verified BOOLEAN NOT NULL DEFAULT FALSE,
    created_by UUID REFERENCES public.profiles(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.user_strategies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    strategy_id UUID NOT NULL REFERENCES public.strategies(id) ON DELETE CASCADE,
    mastery_level TEXT NOT NULL DEFAULT 'discovered' CHECK (mastery_level IN ('discovered', 'practiced', 'competent', 'mastered')),
    practice_attempts INT NOT NULL DEFAULT 0,
    successful_attempts INT NOT NULL DEFAULT 0,
    personal_notes TEXT,
    last_practiced_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(user_id, strategy_id)
);

CREATE TABLE IF NOT EXISTS public.strategy_practice_attempts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    strategy_id UUID NOT NULL REFERENCES public.strategies(id) ON DELETE CASCADE,
    question_id UUID NOT NULL REFERENCES public.questions(id) ON DELETE CASCADE,
    user_selected_answer TEXT NOT NULL,
    is_correct BOOLEAN NOT NULL,
    time_taken_seconds INT NOT NULL DEFAULT 0,
    user_reflected_strategy_applied BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ==============================================================================
-- 8. Resumable Learning Sessions & User Attempts
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.learning_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    module_type TEXT NOT NULL CHECK (module_type IN ('rc_guided', 'pj_interactive', 'ps_matrix', 'ooo_scope', 'sp_cohesion')),
    entity_id UUID NOT NULL,
    session_status TEXT NOT NULL DEFAULT 'in_progress' CHECK (session_status IN ('in_progress', 'completed', 'abandoned')),
    current_step_index INT NOT NULL DEFAULT 0,
    total_steps INT NOT NULL DEFAULT 5,
    session_state_snapshot JSONB NOT NULL DEFAULT '{}'::jsonb,
    score INT NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.learning_session_steps (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES public.learning_sessions(id) ON DELETE CASCADE,
    step_index INT NOT NULL,
    step_type TEXT NOT NULL CHECK (step_type IN (
        'macro_reading', 'paragraph_function', 'author_tone', 'premise_check', 'trap_elimination', 'final_answer', 'strategy_review'
    )),
    prompt_presented TEXT NOT NULL,
    user_response JSONB,
    is_correct BOOLEAN,
    time_spent_seconds INT NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(session_id, step_index)
);

CREATE TABLE IF NOT EXISTS public.user_attempts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    question_id UUID NOT NULL REFERENCES public.questions(id) ON DELETE CASCADE,
    selected_answer TEXT NOT NULL,
    is_correct BOOLEAN NOT NULL,
    time_spent_seconds INT NOT NULL DEFAULT 0,
    attempt_mode TEXT NOT NULL DEFAULT 'untimed_practice' CHECK (attempt_mode IN ('timed_test', 'untimed_practice', 'guided_learning')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ==============================================================================
-- 9. Performance Indexes
-- ==============================================================================
CREATE INDEX IF NOT EXISTS idx_questions_section ON public.questions(section_id);
CREATE INDEX IF NOT EXISTS idx_questions_passage ON public.questions(passage_id);
CREATE INDEX IF NOT EXISTS idx_user_attempts_user_question ON public.user_attempts(user_id, question_id);
CREATE INDEX IF NOT EXISTS idx_extraction_paper_page ON public.extraction_results(paper_id, page_number);
CREATE INDEX IF NOT EXISTS idx_learning_sessions_user_status ON public.learning_sessions(user_id, session_status);
CREATE INDEX IF NOT EXISTS idx_strategies_section_type ON public.strategies(section, question_type);

-- ==============================================================================
-- 10. Row Level Security (RLS) Policies
-- ==============================================================================
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.exam_papers ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.paper_processing_jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.extraction_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.sections ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.rc_passages ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.dilr_sets ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.questions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.answer_key_sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.question_revisions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ai_explanations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.strategies ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_strategies ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.strategy_practice_attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.learning_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.learning_session_steps ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_attempts ENABLE ROW LEVEL SECURITY;

-- Public/Shared Read access for verified learning content
CREATE POLICY "Public read verified passages" ON public.rc_passages FOR SELECT TO authenticated USING (true);
CREATE POLICY "Public read questions" ON public.questions FOR SELECT TO authenticated USING (true);
CREATE POLICY "Public read answer keys" ON public.answer_key_sources FOR SELECT TO authenticated USING (true);
CREATE POLICY "Public read strategies" ON public.strategies FOR SELECT TO authenticated USING (true);
CREATE POLICY "Public read explanations" ON public.ai_explanations FOR SELECT TO authenticated USING (true);

-- User-scoped access for private data
CREATE POLICY "Users access own profiles" ON public.profiles FOR ALL TO authenticated USING (auth.uid() = id);
CREATE POLICY "Users access own user_strategies" ON public.user_strategies FOR ALL TO authenticated USING (auth.uid() = user_id);
CREATE POLICY "Users access own learning_sessions" ON public.learning_sessions FOR ALL TO authenticated USING (auth.uid() = user_id);
CREATE POLICY "Users access own attempts" ON public.user_attempts FOR ALL TO authenticated USING (auth.uid() = user_id);
CREATE POLICY "Users access own papers" ON public.exam_papers FOR ALL TO authenticated USING (auth.uid() = uploaded_by);
