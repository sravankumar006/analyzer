"use client";

import { useState } from "react";
import { Navbar } from "@/components/layout/Navbar";
import { GuidedRCReader, PassageData } from "@/components/varc/GuidedRCReader";
import { BookOpen, Sparkles, ShieldCheck, ChevronRight } from "lucide-react";
import rawPassages from "@/data/cat2025_passages.json";

const passagesList: PassageData[] = rawPassages as PassageData[];

export default function VarcPage() {
  const [selectedPassageIndex, setSelectedPassageIndex] = useState<number>(0);
  const currentPassage = passagesList[selectedPassageIndex] || passagesList[0];

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <main className="flex-1 mx-auto max-w-7xl w-full px-4 sm:px-6 lg:px-8 py-8">
        {/* Header with Exam Breadcrumb */}
        <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="rounded bg-indigo-100 px-2.5 py-0.5 text-xs font-bold text-indigo-700">
                Official Exam Master Sheets
              </span>
              <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                <ShieldCheck className="h-3.5 w-3.5" />
                CAT 2025 Slot 1 Verified Keys
              </span>
            </div>
            <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight sm:text-3xl">
              Reading Comprehension Studio
            </h1>
          </div>

          <div className="flex items-center gap-2 text-xs">
            <span className="text-slate-500">Methodology:</span>
            <span className="font-bold text-indigo-600 bg-white px-3 py-1.5 rounded-lg border border-slate-200 shadow-xs">
              LEARN → RECOGNIZE → APPLY
            </span>
          </div>
        </div>

        {/* Passage Selection Tabs */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
          {passagesList.map((p, idx) => {
            const isSelected = idx === selectedPassageIndex;
            return (
              <button
                key={p.id}
                onClick={() => setSelectedPassageIndex(idx)}
                className={`p-3.5 rounded-xl border text-left transition-all ${
                  isSelected
                    ? "bg-white border-indigo-600 ring-2 ring-indigo-600/20 shadow-sm"
                    : "bg-white/80 border-slate-200 hover:border-slate-300 hover:bg-white"
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <span className={`text-[11px] font-bold uppercase tracking-wider ${isSelected ? "text-indigo-600" : "text-slate-500"}`}>
                    Passage {idx + 1}
                  </span>
                  <span className="text-[10px] text-slate-400 font-medium">
                    {p.word_count}w
                  </span>
                </div>
                <h4 className="text-xs font-bold text-slate-900 line-clamp-1">
                  {p.title}
                </h4>
                <div className="mt-1 text-[10px] text-slate-500">
                  4 Official Questions • Verified
                </div>
              </button>
            );
          })}
        </div>

        {/* Guided RC Reader Component */}
        {currentPassage && <GuidedRCReader passage={currentPassage} />}
      </main>
    </div>
  );
}
