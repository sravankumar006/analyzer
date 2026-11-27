import { Navbar } from "@/components/layout/Navbar";
import { StrategyCard, StrategyData } from "@/components/strategy/StrategyCard";
import { Compass, Sparkles, Filter, ShieldCheck } from "lucide-react";

const curatedStrategies: StrategyData[] = [
  {
    id: "strat-1",
    title: "Tone & Degree of Certainty Elimination",
    section: "VARC",
    question_type: "rc_mcq",
    when_to_use: "When the author expresses moderate, academic skepticism or qualified hypotheses.",
    steps: [
      "Analyze the author's primary attitude: skeptical, descriptive, or prescriptive?",
      "Scan answer options for extreme degree quantifiers ('unquestionably', 'entirely', 'solely', 'never').",
      "Eliminate options asserting unproven absolutes unless the author unambiguously adopted an absolute stance.",
      "Verify the remaining option against the specific qualifying adverbs in the passage."
    ],
    worked_example: {
      "question_snippet": "The author's assessment of technological determinism suggests that...",
      "application_walkthrough": "Author uses 'perhaps disproportionate' in Para 3. Option A claims 'determinism is completely false'. Eliminate Option A for extreme wording. Choose Option C which reflects cautious skepticism.",
      "conclusion": "Moderate options consistently mirror academic journal tone."
    },
    time_saving_benefit: "Cuts RC question elimination time by 30-40 seconds without needing to re-read the entire passage.",
    limitations: "Does not apply if the author is writing an explicit polemic, manifesto, or using deliberate satire.",
    is_system_verified: true,
    mastery_level: "competent"
  },
  {
    id: "strat-2",
    title: "Pronoun & Chronological Anchoring in Para Jumbles",
    section: "VARC",
    question_type: "para_jumble",
    when_to_use: "In 4-sentence or 5-sentence jumbled paragraphs to identify non-negotiable mandatory pairs.",
    steps: [
      "Scan for sentences with demonstrative pronouns ('This phenomenon', 'These developments', 'Such criteria').",
      "Search preceding candidate sentences for the specific plural/singular antecedent noun.",
      "Verify chronological sequence markers ('subsequently', 'initially', 'later on').",
      "Lock the mandatory pair (e.g., [3-1]) and eliminate all permutation choices not preserving this block."
    ],
    worked_example: {
      "question_snippet": "1. These metrics were later standardized. 2. Nineteenth-century factories required timing mechanisms. 3. Such clocks transformed labour discipline.",
      "application_walkthrough": "Sentence 1's 'These metrics' refers to specific measurements established in Sentence 2. Lock Pair (2-1).",
      "conclusion": "Mandatory pairs reduce 4! = 24 possibilities down to 2-3 viable sequences."
    },
    time_saving_benefit: "Resolves TITA and MCQ Para Jumbles in under 90 seconds with high structural precision.",
    limitations: "Fails when sentences use reflexive pronouns or when the topic sentence itself opens with an introductory pronoun.",
    is_system_verified: true,
    mastery_level: "practiced"
  },
  {
    id: "strat-3",
    title: "Scope Shift & Premise Inversion in Para Summary",
    section: "VARC",
    question_type: "para_summary",
    when_to_use: "When choosing among four closely worded summary options.",
    steps: [
      "Check premise coverage: Does the option cover both the problem and the author's conclusion?",
      "Detect scope shifts: Does the option introduce broader global claims not asserted in the paragraph?",
      "Detect causal reversal: Did the author say A causes B, or that B merely coincided with A?",
      "Select the concise synthesis capturing the essential thesis without auxiliary details."
    ],
    worked_example: {
      "question_snippet": "Paragraph discusses urban biodiversity decline due to light pollution in European cities.",
      "application_walkthrough": "Option B claims 'Global wildlife is doomed by artificial lighting'. Eliminate Option B (unwarranted global scope shift).",
      "conclusion": "Retain the option strictly bounded by European urban contexts."
    },
    time_saving_benefit: "Eliminates the top 2 deceptive distractors in under 45 seconds.",
    limitations: "Cannot substitute for understanding the primary causal clause.",
    is_system_verified: true,
    mastery_level: "discovered"
  }
];

export default function StrategiesPage() {
  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <main className="flex-1 mx-auto max-w-7xl w-full px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-wrap items-center justify-between gap-4 mb-8">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="rounded bg-indigo-100 px-2.5 py-0.5 text-xs font-bold text-indigo-700">
                Persistent Knowledge Vault
              </span>
              <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                <ShieldCheck className="h-3 w-3" />
                Vetted 5-Pillar Heuristics
              </span>
            </div>
            <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight sm:text-3xl">
              Strategy Bank & Mastery Vault
            </h1>
            <p className="text-sm text-slate-500 mt-1">
              Reviewed cognitive techniques for CAT 2027. Filter by section, practice drills, and track your active mastery.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button className="flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs font-bold text-slate-700 shadow-sm hover:bg-slate-50">
              <Filter className="h-3.5 w-3.5 text-slate-500" />
              Filter by Section
            </button>
          </div>
        </div>

        {/* Strategy Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {curatedStrategies.map((strat) => (
            <StrategyCard key={strat.id} strategy={strat} />
          ))}
        </div>
      </main>
    </div>
  );
}
