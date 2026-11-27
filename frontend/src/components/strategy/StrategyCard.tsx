"use client";

import { useState } from "react";
import { Eye, ShieldAlert, Zap, AlertTriangle, Clock, CheckCircle2, Bookmark } from "lucide-react";

export interface StrategyData {
  id: string;
  title: string;
  section: string;
  question_type: string;
  when_to_use: string;
  steps: string[];
  worked_example: {
    question_snippet: string;
    application_walkthrough: string;
    conclusion: string;
  };
  time_saving_benefit: string;
  limitations: string;
  is_system_verified: boolean;
  mastery_level?: string;
  personal_notes?: string | null;
}

export function StrategyCard({ strategy }: { strategy: StrategyData }) {
  const [isSaved, setIsSaved] = useState(strategy.mastery_level !== "discovered");
  const [notes, setNotes] = useState(strategy.personal_notes || "");
  const [showNotesEditor, setShowNotesEditor] = useState(false);

  const masteryColors: Record<string, string> = {
    discovered: "bg-slate-100 text-slate-700 border-slate-300",
    practiced: "bg-blue-50 text-blue-700 border-blue-200",
    competent: "bg-indigo-50 text-indigo-700 border-indigo-200",
    mastered: "bg-emerald-50 text-emerald-700 border-emerald-200",
  };

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition-all hover:border-indigo-200 hover:shadow-md">
      <div className="flex flex-wrap items-start justify-between gap-3 border-b border-slate-100 pb-4">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="rounded bg-indigo-100 px-2 py-0.5 text-xs font-bold text-indigo-700">
              {strategy.section}
            </span>
            <span className="rounded bg-slate-100 px-2 py-0.5 text-xs font-semibold text-slate-600">
              {strategy.question_type.toUpperCase()}
            </span>
            <span className={`rounded-full border px-2 py-0.5 text-[11px] font-bold uppercase ${masteryColors[strategy.mastery_level || "discovered"]}`}>
              {strategy.mastery_level || "discovered"}
            </span>
          </div>
          <h3 className="text-lg font-bold text-slate-900">{strategy.title}</h3>
        </div>

        <button
          onClick={() => setIsSaved(!isSaved)}
          className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition-colors ${
            isSaved
              ? "bg-indigo-600 text-white shadow-sm"
              : "border border-slate-200 bg-slate-50 text-slate-700 hover:bg-slate-100"
          }`}
        >
          <Bookmark className="h-3.5 w-3.5" />
          {isSaved ? "Saved to Bank" : "Save Strategy"}
        </button>
      </div>

      <div className="mt-4 space-y-4">
        {/* Pillar 1: Recognition & When to Use */}
        <div className="rounded-lg bg-indigo-50/60 p-3.5 border border-indigo-100">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-indigo-800 mb-1">
            <Eye className="h-4 w-4" />
            Pillar 1: Recognition Cue (15s Spotting)
          </div>
          <p className="text-sm font-medium text-slate-800">{strategy.when_to_use}</p>
        </div>

        {/* Pillar 2: Solving Strategy */}
        <div>
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-600 mb-2">
            Pillar 2: Step-by-Step Cognitive Algorithm
          </h4>
          <ol className="list-decimal space-y-1.5 pl-5 text-sm text-slate-700">
            {strategy.steps.map((step, idx) => (
              <li key={idx} className="font-normal">{step}</li>
            ))}
          </ol>
        </div>

        {/* Worked Example */}
        {strategy.worked_example && (
          <div className="rounded-lg border border-slate-200 bg-slate-50 p-3.5 text-xs">
            <div className="font-bold text-slate-800 mb-1">Worked Application Example:</div>
            <p className="italic text-slate-600 mb-1">"{strategy.worked_example.question_snippet}"</p>
            <p className="text-slate-700 font-medium">{strategy.worked_example.application_walkthrough}</p>
          </div>
        )}

        {/* Pillar 3 & 4: Time Saver & Traps */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div className="rounded-lg bg-emerald-50 p-3 border border-emerald-100">
            <div className="flex items-center gap-1.5 text-xs font-bold text-emerald-800 mb-1">
              <Zap className="h-3.5 w-3.5" />
              Pillar 3: Time Saver
            </div>
            <p className="text-xs text-emerald-950">{strategy.time_saving_benefit}</p>
          </div>

          <div className="rounded-lg bg-amber-50 p-3 border border-amber-200">
            <div className="flex items-center gap-1.5 text-xs font-bold text-amber-800 mb-1">
              <ShieldAlert className="h-3.5 w-3.5" />
              Pillar 4: Common Trap Avoided
            </div>
            <p className="text-xs text-amber-950">Preempts extreme degree distractor options and scope shifts.</p>
          </div>
        </div>

        {/* Pillar 5: Strategy Limitations */}
        <div className="rounded-lg bg-red-50 p-3 border border-red-100">
          <div className="flex items-center gap-1.5 text-xs font-bold text-red-800 mb-1">
            <AlertTriangle className="h-3.5 w-3.5" />
            Pillar 5: Explicit Limitations (When NOT to Use)
          </div>
          <p className="text-xs text-red-950">{strategy.limitations}</p>
        </div>
      </div>
    </div>
  );
}
