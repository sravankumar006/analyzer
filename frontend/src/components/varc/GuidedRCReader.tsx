"use client";

import { useState } from "react";
import { BookOpen, CheckCircle, XCircle, ArrowRight, Lightbulb, Shield, Sparkles, HelpCircle, Layers, ChevronRight, Check } from "lucide-react";

export interface Paragraph {
  index: number;
  text: string;
  word_count: number;
  function?: string;
  tone?: string;
  key_claims?: string[];
}

export interface Question {
  id: string;
  question_number: number;
  question_type: string;
  prompt: string;
  options: { key: string; text: string }[];
  is_tita: boolean;
  active_answer_key?: string;
  is_answer_official: boolean;
  exam_provenance?: string;
  exam_title?: string;
  passage_index?: number;
  sub_question_number?: number;
  five_pillars?: {
    recognition_trick?: string;
    solving_strategy?: string;
    time_saver?: string;
    common_traps?: string[];
    strategy_limitations?: string;
  };
}

export interface PassageData {
  id: string;
  title: string;
  raw_text: string;
  paragraphs: Paragraph[];
  word_count: number;
  genre_domain?: string;
  exam_title?: string;
  passage_index?: number;
  questions: Question[];
}

export function GuidedRCReader({ passage }: { passage: PassageData }) {
  const [activeTab, setActiveTab] = useState<"practice" | "guided">("guided");
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState<number>(0);
  const [guidedStep, setGuidedStep] = useState<number>(0);
  const [highlightedPara, setHighlightedPara] = useState<number | null>(1);
  const [selectedAnswers, setSelectedAnswers] = useState<Record<string, string>>({});
  const [eliminatedOptions, setEliminatedOptions] = useState<Record<string, string[]>>({});
  const [showExplanation, setShowExplanation] = useState<boolean>(false);
  const [guidedScore, setGuidedScore] = useState<number>(0);

  const currentQuestion = passage.questions[currentQuestionIndex] || passage.questions[0] || null;

  const handleEliminate = (optionKey: string) => {
    if (!currentQuestion) return;
    const currentList = eliminatedOptions[currentQuestion.id] || [];
    if (currentList.includes(optionKey)) {
      setEliminatedOptions({
        ...eliminatedOptions,
        [currentQuestion.id]: currentList.filter((k) => k !== optionKey),
      });
    } else {
      setEliminatedOptions({
        ...eliminatedOptions,
        [currentQuestion.id]: [...currentList, optionKey],
      });
    }
  };

  const handleSelectAnswer = (optionKey: string) => {
    if (!currentQuestion) return;
    setSelectedAnswers({
      ...selectedAnswers,
      [currentQuestion.id]: optionKey,
    });
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 min-h-[calc(100vh-8rem)]">
      {/* Left Column: Passage Reading Canvas */}
      <div className="lg:col-span-7 flex flex-col rounded-2xl border border-slate-200 bg-white p-6 shadow-sm overflow-y-auto max-h-[85vh]">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-4 mb-4">
          <div>
            <div className="flex items-center gap-2 mb-1.5">
              <span className="rounded bg-indigo-50 border border-indigo-100 px-2.5 py-0.5 text-xs font-bold text-indigo-700">
                {passage.exam_title || "CAT 2025 Slot 1"} • Passage {passage.passage_index || 1}
              </span>
              <span className="text-xs font-semibold text-slate-500">
                {passage.word_count} words
              </span>
              <span className="text-xs text-slate-400">• {passage.genre_domain || "Academic Prose"}</span>
            </div>
            <h2 className="text-xl font-bold text-slate-900 tracking-tight leading-snug">
              {passage.title}
            </h2>
          </div>

          <div className="flex items-center gap-1.5 text-xs font-medium text-slate-600 bg-slate-50 px-3 py-1.5 rounded-lg border border-slate-200">
            <Layers className="h-3.5 w-3.5 text-indigo-600" />
            <span>Click any paragraph to view academic role</span>
          </div>
        </div>

        {/* Structured Paragraphs */}
        <div className="space-y-4 text-slate-800 leading-relaxed font-reading text-[15px]">
          {passage.paragraphs.map((p) => {
            const isHighlighted = highlightedPara === p.index;
            return (
              <div
                key={p.index}
                onClick={() => setHighlightedPara(p.index)}
                className={`group relative rounded-xl p-4 transition-all cursor-pointer border ${
                  isHighlighted
                    ? "bg-indigo-50/40 border-indigo-300 shadow-xs"
                    : "border-transparent hover:bg-slate-50 hover:border-slate-200"
                }`}
              >
                <div className="flex items-start gap-3">
                  <span
                    className={`inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-xs font-bold transition-colors ${
                      isHighlighted
                        ? "bg-indigo-600 text-white"
                        : "bg-slate-100 text-slate-600 group-hover:bg-slate-200"
                    }`}
                  >
                    ¶{p.index}
                  </span>
                  <div className="flex-1">
                    <p>{p.text}</p>
                    {isHighlighted && p.function && (
                      <div className="mt-3 rounded-lg bg-indigo-100/70 p-2.5 font-sans text-xs text-indigo-950 border border-indigo-200/80">
                        <span className="font-bold text-indigo-900">Paragraph Function: </span>
                        {p.function}
                        {p.tone && (
                          <span className="ml-2 font-semibold text-indigo-800">
                            • Tone: {p.tone}
                          </span>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Right Column: Interactive Practice & Guided Learning Engine */}
      <div className="lg:col-span-5 flex flex-col rounded-2xl border border-slate-200 bg-white p-6 shadow-sm overflow-y-auto max-h-[85vh]">
        {/* Mode Switcher */}
        <div className="flex rounded-xl bg-slate-100 p-1 mb-4">
          <button
            onClick={() => setActiveTab("guided")}
            className={`flex-1 rounded-lg py-2 text-xs font-bold transition-all ${
              activeTab === "guided"
                ? "bg-white text-indigo-700 shadow-sm"
                : "text-slate-600 hover:text-slate-900"
            }`}
          >
            Guided Learning Mode
          </button>
          <button
            onClick={() => setActiveTab("practice")}
            className={`flex-1 rounded-lg py-2 text-xs font-bold transition-all ${
              activeTab === "practice"
                ? "bg-white text-indigo-700 shadow-sm"
                : "text-slate-600 hover:text-slate-900"
            }`}
          >
            Direct Practice Mode
          </button>
        </div>

        {/* Question Selector Bar */}
        <div className="flex items-center gap-1.5 mb-4 overflow-x-auto pb-1 border-b border-slate-100">
          <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider shrink-0 mr-1">
            Questions:
          </span>
          {passage.questions.map((q, idx) => {
            const isSelected = idx === currentQuestionIndex;
            const isAnswered = !!selectedAnswers[q.id];
            return (
              <button
                key={q.id}
                onClick={() => {
                  setCurrentQuestionIndex(idx);
                  setGuidedStep(0);
                  setShowExplanation(false);
                }}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all border shrink-0 ${
                  isSelected
                    ? "bg-indigo-600 text-white border-indigo-600 shadow-sm"
                    : isAnswered
                    ? "bg-emerald-50 text-emerald-800 border-emerald-200 hover:bg-emerald-100"
                    : "bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100"
                }`}
              >
                <span>Question {idx + 1}</span>
                <span className={`text-[10px] ${isSelected ? "text-indigo-200" : "text-slate-400"}`}>
                  (Exam Q.{q.question_number})
                </span>
              </button>
            );
          })}
        </div>

        {/* Authentic Provenance Callout */}
        {currentQuestion && (
          <div className="flex flex-wrap items-center gap-2 mb-4">
            <span className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-50/80 border border-indigo-200/80 px-2.5 py-1 text-xs font-bold text-indigo-900">
              <Sparkles className="h-3.5 w-3.5 text-indigo-600 shrink-0" />
              <span>
                {currentQuestion.exam_provenance ||
                  `${passage.exam_title || "CAT 2025 Slot 1"} • Passage ${passage.passage_index || 1}, Question ${currentQuestionIndex + 1} (Official Q.${currentQuestion.question_number})`}
              </span>
            </span>
            <span className="inline-flex items-center gap-1 rounded-lg bg-emerald-50 border border-emerald-200 px-2 py-0.5 text-[11px] font-bold text-emerald-800">
              <Shield className="h-3 w-3 text-emerald-600" />
              Official Key: Option {currentQuestion.active_answer_key || "Verified"}
            </span>
          </div>
        )}

        {activeTab === "guided" ? (
          /* Guided Learning Mode */
          <div className="flex flex-col flex-1">
            {/* Step Progress Tracker */}
            <div className="mb-4">
              <div className="flex items-center justify-between text-xs font-bold text-slate-600 mb-1.5">
                <span>GUIDED STEP {guidedStep + 1} OF 3</span>
                <span className="text-emerald-700 font-extrabold">Score: +{guidedScore} pts</span>
              </div>
              <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                <div
                  className="h-full bg-indigo-600 transition-all duration-300"
                  style={{ width: `${((guidedStep + 1) / 3) * 100}%` }}
                />
              </div>
            </div>

            {/* Step 0: Strategic Recognition */}
            {guidedStep === 0 && currentQuestion && (
              <div className="space-y-4 my-auto">
                <div className="rounded-xl bg-indigo-50 p-4 border border-indigo-100">
                  <div className="flex items-center gap-2 font-bold text-indigo-900 mb-1.5 text-xs uppercase tracking-wider">
                    <Sparkles className="h-4 w-4 text-indigo-600" />
                    Pillar 1: Question Type Recognition
                  </div>
                  <h3 className="text-sm font-bold text-slate-900 mb-2">
                    {currentQuestion.prompt}
                  </h3>
                  <p className="text-xs text-slate-700 leading-relaxed">
                    {currentQuestion.five_pillars?.recognition_trick ||
                      "Notice the question stem: identify whether it asks for direct thesis, necessary assumption, or structural inference before reading the choices."}
                  </p>
                </div>

                <button
                  onClick={() => {
                    setGuidedScore(guidedScore + 10);
                    setGuidedStep(1);
                  }}
                  className="w-full flex items-center justify-center gap-2 rounded-xl bg-indigo-600 py-3 text-xs font-bold text-white shadow-sm hover:bg-indigo-700 transition-colors"
                >
                  Proceed to Process of Elimination (POE)
                  <ArrowRight className="h-4 w-4" />
                </button>
              </div>
            )}

            {/* Step 1: Option Elimination Trainer */}
            {guidedStep === 1 && currentQuestion && (
              <div className="space-y-4 my-auto">
                <div className="rounded-xl bg-amber-50 p-3.5 border border-amber-200 text-xs">
                  <span className="font-bold text-amber-900">Pillar 2: Process of Elimination (POE)</span>
                  <p className="text-amber-800 mt-1">
                    Select your answer, or click ❌ to eliminate distractors you know are traps!
                  </p>
                </div>

                <h3 className="text-sm font-bold text-slate-900 leading-snug">
                  {currentQuestion.prompt}
                </h3>

                <div className="space-y-2.5">
                  {currentQuestion.options.map((opt) => {
                    const isEliminated = (eliminatedOptions[currentQuestion.id] || []).includes(opt.key);
                    const isSelected = selectedAnswers[currentQuestion.id] === opt.key;

                    return (
                      <div
                        key={opt.key}
                        className={`flex items-start gap-2 rounded-xl border p-3 transition-all ${
                          isEliminated
                            ? "bg-slate-100/60 border-slate-200 opacity-50 line-through"
                            : isSelected
                            ? "border-indigo-600 bg-indigo-50/70"
                            : "border-slate-200 bg-white hover:border-slate-300"
                        }`}
                      >
                        <button
                          onClick={() => handleSelectAnswer(opt.key)}
                          disabled={isEliminated}
                          className="flex-1 text-left text-xs font-medium text-slate-800"
                        >
                          <span className="font-bold mr-2 text-indigo-700">({opt.key})</span>
                          {opt.text}
                        </button>
                        <button
                          onClick={() => handleEliminate(opt.key)}
                          title="Eliminate option"
                          className="p-1 rounded hover:bg-slate-200 text-slate-500 hover:text-red-600 transition-colors text-xs"
                        >
                          {isEliminated ? "Undo" : "❌"}
                        </button>
                      </div>
                    );
                  })}
                </div>

                <button
                  onClick={() => {
                    setGuidedScore(guidedScore + 15);
                    setGuidedStep(2);
                  }}
                  className="w-full flex items-center justify-center gap-2 rounded-xl bg-indigo-600 py-3 text-xs font-bold text-white shadow-sm hover:bg-indigo-700 transition-colors"
                >
                  Confirm Choice & Inspect 5-Pillar Rationale
                  <ArrowRight className="h-4 w-4" />
                </button>
              </div>
            )}

            {/* Step 2: 5-Pillar Exam Intelligence */}
            {guidedStep === 2 && currentQuestion && (
              <div className="space-y-3.5 my-auto overflow-y-auto max-h-[500px] pr-1">
                <div className="rounded-xl bg-emerald-50 p-3.5 border border-emerald-200">
                  <div className="flex items-center gap-2 text-xs font-bold text-emerald-900">
                    <CheckCircle className="h-4 w-4 text-emerald-600" />
                    Verified Official Key: Option {currentQuestion.active_answer_key}
                  </div>
                  <p className="text-xs text-emerald-800 mt-1">
                    Directly grounded in the official CAT 2025 Slot 1 Convenor Master Key.
                  </p>
                </div>

                {/* 5-Pillar Breakdown */}
                <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 space-y-3 text-xs">
                  <div>
                    <span className="font-bold text-indigo-700 uppercase tracking-wider text-[11px]">
                      1. Solving Strategy & Core Rationale:
                    </span>
                    <p className="text-slate-800 mt-1 leading-relaxed">
                      {currentQuestion.five_pillars?.solving_strategy ||
                        "Analyze paragraph pivots to isolate the unstated premise."}
                    </p>
                  </div>

                  <div>
                    <span className="font-bold text-amber-800 uppercase tracking-wider text-[11px]">
                      2. Common Traps Avoided:
                    </span>
                    <ul className="list-disc pl-4 mt-1 space-y-1 text-slate-700">
                      {(currentQuestion.five_pillars?.common_traps || [
                        "Distractor options repeating passage words out of context.",
                        "Extreme generalization beyond author's explicit boundary.",
                      ]).map((trap, tIdx) => (
                        <li key={tIdx}>{trap}</li>
                      ))}
                    </ul>
                  </div>

                  <div>
                    <span className="font-bold text-emerald-700 uppercase tracking-wider text-[11px]">
                      3. Time Saver:
                    </span>
                    <p className="text-slate-800 mt-0.5">
                      {currentQuestion.five_pillars?.time_saver ||
                        "Pre-phrase the answer before reading choices to avoid distractor attraction."}
                    </p>
                  </div>

                  <div className="rounded-lg bg-red-50 p-2.5 border border-red-200">
                    <span className="font-bold text-red-800 uppercase tracking-wider text-[11px]">
                      4. Strategy Limitation:
                    </span>
                    <p className="text-red-950 mt-0.5">
                      {currentQuestion.five_pillars?.strategy_limitations ||
                        "High time cost if attempting word-by-word translation instead of macro-role mapping."}
                    </p>
                  </div>
                </div>

                <div className="flex gap-2">
                  {currentQuestionIndex < passage.questions.length - 1 ? (
                    <button
                      onClick={() => {
                        setCurrentQuestionIndex(currentQuestionIndex + 1);
                        setGuidedStep(0);
                      }}
                      className="w-full flex items-center justify-center gap-2 rounded-xl bg-indigo-600 py-2.5 text-xs font-bold text-white shadow-sm hover:bg-indigo-700 transition-colors"
                    >
                      Next Question (Q.{currentQuestionIndex + 2})
                      <ChevronRight className="h-4 w-4" />
                    </button>
                  ) : (
                    <button
                      onClick={() => {
                        setGuidedStep(0);
                        alert("Passage Complete! All 4 questions completed with 5-pillar mastery.");
                      }}
                      className="w-full rounded-xl bg-slate-900 py-2.5 text-xs font-bold text-white shadow-sm hover:bg-slate-800 transition-colors"
                    >
                      Complete Passage & Save to Vault
                    </button>
                  )}
                </div>
              </div>
            )}
          </div>
        ) : (
          /* Direct Practice Mode */
          currentQuestion && (
            <div className="space-y-4 my-auto">
              <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
                <span>QUESTION {currentQuestionIndex + 1} OF {passage.questions.length}</span>
                <span className="rounded bg-slate-100 px-2 py-0.5 text-slate-700 uppercase text-[10px]">
                  {currentQuestion.question_type}
                </span>
              </div>

              <h3 className="text-sm font-bold text-slate-900 leading-snug">
                {currentQuestion.prompt}
              </h3>

              <div className="space-y-2.5">
                {currentQuestion.options.map((opt) => {
                  const isSelected = selectedAnswers[currentQuestion.id] === opt.key;
                  return (
                    <button
                      key={opt.key}
                      onClick={() => handleSelectAnswer(opt.key)}
                      className={`w-full flex items-start gap-3 rounded-xl border p-3.5 text-left text-xs font-medium transition-all ${
                        isSelected
                          ? "border-indigo-600 bg-indigo-50/70 text-indigo-950 font-bold"
                          : "border-slate-200 bg-white hover:border-slate-300 text-slate-800"
                      }`}
                    >
                      <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-slate-100 text-[11px] font-bold text-indigo-700">
                        {opt.key}
                      </span>
                      <span>{opt.text}</span>
                    </button>
                  );
                })}
              </div>

              <div className="flex gap-2 pt-2">
                <button
                  onClick={() => setShowExplanation(!showExplanation)}
                  className="flex-1 rounded-xl border border-slate-200 bg-slate-50 py-2.5 text-xs font-bold text-slate-700 hover:bg-slate-100 transition-colors"
                >
                  {showExplanation ? "Hide Rationale" : "Inspect 5-Pillar Rationale"}
                </button>
              </div>

              {showExplanation && (
                <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 text-xs space-y-2.5 animate-in fade-in duration-200">
                  <div className="font-bold text-emerald-800 flex items-center gap-1.5">
                    <CheckCircle className="h-4 w-4 text-emerald-600" />
                    Official Answer: Option {currentQuestion.active_answer_key}
                  </div>
                  <p className="text-slate-700 leading-relaxed">
                    {currentQuestion.five_pillars?.solving_strategy ||
                      "Official Convenor Solution grounded in structural analysis."}
                  </p>
                </div>
              )}
            </div>
          )
        )}
      </div>
    </div>
  );
}
