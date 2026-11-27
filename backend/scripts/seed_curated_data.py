import uuid
from sqlalchemy import select
from app.core.database import SessionLocal, engine
from app.models.base import Base
from app.models.user import Profile
from app.models.paper import ExamPaper, Section
from app.models.passage import RCPassage
from app.models.question import Question, AnswerKeySource
from app.models.strategy import Strategy


def seed():
    print("Initializing database tables...")
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as session:
        # If running on PostgreSQL with Supabase Auth, ensure demo user exists in auth.users
        from sqlalchemy import text
        demo_user_id = uuid.UUID("00000000-0000-0000-0000-000000000001")
        if "postgresql" in str(engine.url):
            try:
                session.execute(text("""
                    INSERT INTO auth.users (id, email, raw_user_meta_data, role, aud)
                    VALUES (:id, 'student@catintelligence.local', '{"display_name": "CAT 2027 Aspirant"}', 'authenticated', 'authenticated')
                    ON CONFLICT (id) DO NOTHING;
                """), {"id": demo_user_id})
                session.commit()
            except Exception as e:
                print("Note on auth.users insert:", e)
                session.rollback()

        # Check if already seeded
        res = session.execute(select(Profile).filter(Profile.email == "student@catintelligence.local"))
        demo_user = res.scalar_one_or_none()
        if not demo_user:
            print("Creating demo profile...")
            demo_user = Profile(
                id=demo_user_id,
                email="student@catintelligence.local",
                display_name="CAT 2027 Aspirant",
                role="student",
                target_cat_year=2027
            )
            session.add(demo_user)
            session.flush()

        print("Seeding canonical Strategy Bank...")
        strategies = [
            Strategy(
                id=uuid.uuid4(),
                title="Tone & Degree of Certainty Elimination",
                section="VARC",
                question_type="rc_mcq",
                when_to_use="When author expresses moderate, academic skepticism or qualified hypotheses.",
                steps=[
                    "Analyze the author's primary attitude: skeptical, descriptive, or prescriptive?",
                    "Scan answer options for extreme degree quantifiers ('unquestionably', 'entirely', 'solely', 'never').",
                    "Eliminate options asserting unproven absolutes unless the author unambiguously adopted an absolute stance.",
                    "Verify the remaining option against the specific qualifying adverbs in the passage."
                ],
                worked_example={
                    "question_snippet": "The author's assessment of technological determinism suggests that...",
                    "application_walkthrough": "Author uses 'perhaps disproportionate' in Para 3. Option A claims 'determinism is completely false'. Eliminate Option A for extreme wording. Choose Option C which reflects cautious skepticism.",
                    "conclusion": "Moderate options consistently mirror academic journal tone."
                },
                time_saving_benefit="Cuts RC question elimination time by 30-40 seconds without needing to re-read the entire passage.",
                limitations="Does not apply if the author is writing an explicit polemic, manifesto, or using deliberate satire.",
                is_system_verified=True
            ),
            Strategy(
                id=uuid.uuid4(),
                title="Pronoun & Chronological Anchoring in Para Jumbles",
                section="VARC",
                question_type="para_jumble",
                when_to_use="In 4-sentence or 5-sentence jumbled paragraphs to identify non-negotiable mandatory pairs.",
                steps=[
                    "Scan for sentences with demonstrative pronouns ('This phenomenon', 'These developments', 'Such criteria').",
                    "Search preceding candidate sentences for the specific plural/singular antecedent noun.",
                    "Verify chronological sequence markers ('subsequently', 'initially', 'later on').",
                    "Lock the mandatory pair (e.g., [3-1]) and eliminate all permutation choices not preserving this block."
                ],
                worked_example={
                    "question_snippet": "1. These metrics were later standardized. 2. Nineteenth-century factories required timing mechanisms. 3. Such clocks transformed labour discipline.",
                    "application_walkthrough": "Sentence 1's 'These metrics' refers to specific measurements established in Sentence 2. Lock Pair (2-1).",
                    "conclusion": "Mandatory pairs reduce $4! = 24$ possibilities down to 2-3 viable sequences."
                },
                time_saving_benefit="Resolves TITA and MCQ Para Jumbles in under 90 seconds with high structural precision.",
                limitations="Fails when sentences use reflexive pronouns or when the topic sentence itself opens with an introductory pronoun.",
                is_system_verified=True
            ),
            Strategy(
                id=uuid.uuid4(),
                title="Scope Shift & Premise Inversion in Para Summary",
                section="VARC",
                question_type="para_summary",
                when_to_use="When choosing among four closely worded summary options.",
                steps=[
                    "Check premise coverage: Does the option cover both the problem and the author's conclusion?",
                    "Detect scope shifts: Does the option introduce broader global claims not asserted in the paragraph?",
                    "Detect causal reversal: Did the author say A causes B, or that B merely coincided with A?",
                    "Select the concise synthesis capturing the essential thesis without auxiliary details."
                ],
                worked_example={
                    "question_snippet": "Paragraph discusses urban biodiversity decline due to light pollution in European cities.",
                    "application_walkthrough": "Option B claims 'Global wildlife is doomed by artificial lighting'. Eliminate Option B (unwarranted global scope shift).",
                    "conclusion": "Retain the option strictly bounded by European urban contexts."
                },
                time_saving_benefit="Eliminates the top 2 deceptive distractors in under 45 seconds.",
                limitations="Cannot substitute for understanding the primary causal clause.",
                is_system_verified=True
            )
        ]
        session.add_all(strategies)
        session.flush()

        print("Seeding canonical CAT paper & curated RC passage...")
        paper = ExamPaper(
            id=uuid.uuid4(),
            uploaded_by=demo_user.id,
            title="CAT 2023 Slot 1 (Curated Benchmark)",
            year=2023,
            slot="Slot 1",
            storage_path="canonical/cat_2023_slot_1.pdf",
            file_hash="canonical_seed_hash_2023_s1",
            file_size_bytes=1048576,
            total_pages=28,
            status="verified"
        )
        session.add(paper)
        session.flush()

        section = Section(
            id=uuid.uuid4(),
            paper_id=paper.id,
            section_type="VARC",
            display_order=1
        )
        session.add(section)
        session.flush()

        passage_raw = (
            "For centuries, the measurement of time was an approximation tied to solar cycles and agricultural rhythms. "
            "However, the onset of industrial manufacturing necessitated a profound restructuring of temporal perception. "
            "Factory owners quickly realized that coordinated human labor required synchronous discipline; individual pacing "
            "was incompatible with the relentless rhythm of steam-powered machinery.\n\n"
            "This transition was neither natural nor uncontested. Early textile workers actively resisted the clock, viewing "
            "standardized hours as an unnatural imposition on personal autonomy. Riots and sabotage of factory timepieces "
            "were frequent occurrences across northern England. Yet, economic necessity and punitive wage deductions gradually "
            "normalized the new regime. Time was no longer something one experienced; it was something one spent, saved, or wasted.\n\n"
            "Contemporary historians often attribute this shift purely to technological innovations like the escapement clock. "
            "Yet, this explanation reverses cause and effect. The technology emerged because the socio-economic order "
            "demanded it, not vice versa. Standardized time was fundamentally a social instrument of capitalist productivity, "
            "designed to quantify and extract human output with mechanical precision."
        )

        passage = RCPassage(
            id=uuid.uuid4(),
            section_id=section.id,
            title="The Mechanization of Time & Industrial Discipline",
            raw_text=passage_raw,
            paragraphs=[
                {
                    "index": 1,
                    "text": "For centuries, the measurement of time was an approximation tied to solar cycles and agricultural rhythms. However, the onset of industrial manufacturing necessitated a profound restructuring of temporal perception. Factory owners quickly realized that coordinated human labor required synchronous discipline; individual pacing was incompatible with the relentless rhythm of steam-powered machinery.",
                    "word_count": 52,
                    "function": "Introduces the historical shift from cyclical natural time to industrial synchrony.",
                    "tone": "Analytical & Historical",
                    "key_claims": ["Pre-industrial time was cyclical and approximate", "Industrial labor demanded synchronous temporal discipline"]
                },
                {
                    "index": 2,
                    "text": "This transition was neither natural nor uncontested. Early textile workers actively resisted the clock, viewing standardized hours as an unnatural imposition on personal autonomy. Riots and sabotage of factory timepieces were frequent occurrences across northern England. Yet, economic necessity and punitive wage deductions gradually normalized the new regime. Time was no longer something one experienced; it was something one spent, saved, or wasted.",
                    "word_count": 65,
                    "function": "Presents empirical evidence of worker resistance and the commodification of time.",
                    "tone": "Evaluative & Empirically Grounded",
                    "key_claims": ["Workers actively resisted standardized time", "Time transformed from an experiential flow to an economic commodity"]
                },
                {
                    "index": 3,
                    "text": "Contemporary historians often attribute this shift purely to technological innovations like the escapement clock. Yet, this explanation reverses cause and effect. The technology emerged because the socio-economic order demanded it, not vice versa. Standardized time was fundamentally a social instrument of capitalist productivity, designed to quantify and extract human output with mechanical precision.",
                    "word_count": 56,
                    "function": "Refutes the techno-determinist hypothesis and asserts the primacy of socio-economic drivers.",
                    "tone": "Critical & Persuasive",
                    "key_claims": ["Technology did not cause the shift; social and economic demands catalyzed the technology"]
                }
            ],
            word_count=173,
            genre_domain="Economic History / Sociology",
            source_attribution="Adapted from Studies in Industrial Sociology",
            content_state="expert_verified"
        )
        session.add(passage)
        session.flush()

        # Questions for the RC passage
        q1 = Question(
            id=uuid.uuid4(),
            section_id=section.id,
            passage_id=passage.id,
            question_number=1,
            question_type="rc_mcq",
            prompt="Which of the following best expresses the primary argument of the passage regarding the emergence of standardized time?",
            options=[
                {"key": "A", "text": "Technological breakthroughs like the escapement clock forced society to reorganize industrial labor around mechanical hours."},
                {"key": "B", "text": "Standardized time was primarily an economic instrument demanded by industrial capitalism rather than an accidental byproduct of clock technology."},
                {"key": "C", "text": "Textile workers successfully prevented the imposition of rigid schedules through persistent timepiece sabotage."},
                {"key": "D", "text": "Pre-industrial societies experienced greater economic productivity due to natural, stress-free temporal cycles."}
            ],
            is_tita=False,
            content_state="expert_verified",
            extraction_confidence=1.0
        )
        session.add(q1)
        session.flush()

        key1 = AnswerKeySource(
            id=uuid.uuid4(),
            question_id=q1.id,
            correct_answer="B",
            source_type="official_convenor",
            verified_by=demo_user.id,
            verification_notes="Matches canonical author thesis in Paragraph 3: 'The technology emerged because the socio-economic order demanded it, not vice versa.'",
            is_active_key=True
        )
        session.add(key1)

        q2 = Question(
            id=uuid.uuid4(),
            section_id=section.id,
            passage_id=passage.id,
            question_number=2,
            question_type="rc_mcq",
            prompt="The author mentions 'riots and sabotage of factory timepieces' in Paragraph 2 primarily to:",
            options=[
                {"key": "A", "text": "Highlight the extreme unreliability and mechanical fragility of early 19th-century clocks."},
                {"key": "B", "text": "Demonstrate that the transition to industrial time was an ideological struggle actively contested by workers."},
                {"key": "C", "text": "Argue that northern England suffered severe industrial regression compared to other manufacturing hubs."},
                {"key": "D", "text": "Show that punitive wage deductions were inadequate for enforcing punctuality."}
            ],
            is_tita=False,
            content_state="expert_verified",
            extraction_confidence=1.0
        )
        session.add(q2)
        session.flush()

        key2 = AnswerKeySource(
            id=uuid.uuid4(),
            question_id=q2.id,
            correct_answer="B",
            source_type="official_convenor",
            verified_by=demo_user.id,
            verification_notes="Directly supports sentence 1 of Para 2: 'This transition was neither natural nor uncontested.'",
            is_active_key=True
        )
        session.add(key2)

        session.commit()
        print("Database successfully seeded with benchmark CAT VARC data and Strategy Bank!")


if __name__ == "__main__":
    seed()
