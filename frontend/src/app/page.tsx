import Link from "next/link";
import { siteConfig } from "@/config/site";
import { Navbar } from "@/components/layout/Navbar";
import { ArrowRight, BookOpen, Compass, CheckCircle2, Zap, Target, ShieldCheck, Sparkles } from "lucide-react";

export default function HomePage() {
  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      {/* Hero Section */}
      <section className="relative overflow-hidden pt-12 pb-20 lg:pt-20 lg:pb-28 border-b border-slate-200 bg-white">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="max-w-3xl">
            <div className="inline-flex items-center gap-2 rounded-full bg-indigo-50 px-3.5 py-1 text-xs font-bold text-indigo-700 border border-indigo-200 mb-6">
              <Sparkles className="h-3.5 w-3.5" />
              Engineered for CAT 2027 Aspirants
            </div>

            <h1 className="text-4xl font-extrabold tracking-tight text-slate-900 sm:text-5xl lg:text-6xl">
              Don't just practice questions.{" "}
              <span className="text-indigo-600 block sm:inline">Master cognitive solving patterns.</span>
            </h1>

            <p className="mt-6 text-lg text-slate-600 leading-relaxed font-normal">
              {siteConfig.name} is an intelligent, interactive preparation platform. Deconstruct complex
              Reading Comprehension passages, spot distractor traps in 15 seconds, and build your
              persistent personal Strategy Bank.
            </p>

            <div className="mt-8 flex flex-wrap gap-4">
              <Link
                href="/learn/varc"
                className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-6 py-3.5 text-sm font-bold text-white shadow-sm hover:bg-indigo-700 transition-colors"
              >
                Launch VARC Guided Engine
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                href="/strategies"
                className="inline-flex items-center gap-2 rounded-xl border border-slate-300 bg-white px-6 py-3.5 text-sm font-bold text-slate-700 hover:bg-slate-50 transition-colors"
              >
                Explore Strategy Bank
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* 4-Stage Learning Philosophy */}
      <section className="py-16 bg-slate-50 border-b border-slate-200">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-12">
            <h2 className="text-xs font-bold uppercase tracking-widest text-indigo-600">
              The Learning Methodology
            </h2>
            <p className="mt-2 text-2xl font-extrabold tracking-tight text-slate-900 sm:text-3xl">
              LEARN → RECOGNIZE → APPLY → ACCELERATE
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {siteConfig.learningPhilosophy.map((item) => (
              <div
                key={item.step}
                className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm hover:border-indigo-300 transition-all"
              >
                <span className="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-100 font-bold text-indigo-700 text-sm mb-4">
                  0{item.step}
                </span>
                <h3 className="text-base font-bold text-slate-900 mb-2">{item.label}</h3>
                <p className="text-xs text-slate-600 leading-relaxed">{item.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Section Support Gateways */}
      <section className="py-16 bg-white flex-1">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-wrap items-center justify-between gap-4 mb-10">
            <div>
              <h2 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
                CAT Examination Sections
              </h2>
              <p className="text-sm text-slate-500 mt-1">
                Initially focused on deep VARC pedagogy, engineered to scale to all three sections.
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {siteConfig.sections.map((section) => (
              <div
                key={section.id}
                className="flex flex-col justify-between rounded-2xl border border-slate-200 p-6 shadow-sm transition-all hover:border-indigo-300 hover:shadow-md"
              >
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <span className="rounded bg-indigo-100 px-2.5 py-0.5 text-xs font-bold text-indigo-700">
                      {section.code}
                    </span>
                    <span
                      className={`rounded-full px-2 py-0.5 text-[10px] font-extrabold uppercase ${
                        section.status === "active"
                          ? "bg-emerald-100 text-emerald-800"
                          : "bg-slate-100 text-slate-600"
                      }`}
                    >
                      {section.status === "active" ? "Primary Live Focus" : "Architecture Ready"}
                    </span>
                  </div>
                  <h3 className="text-lg font-bold text-slate-900 mb-1">{section.name}</h3>
                  <p className="text-xs font-medium text-indigo-600 mb-3">{section.tagline}</p>
                  <p className="text-xs text-slate-600 leading-relaxed">{section.description}</p>
                </div>

                <div className="mt-6 pt-4 border-t border-slate-100">
                  {section.status === "active" ? (
                    <Link
                      href={`/learn/${section.id}`}
                      className="inline-flex items-center gap-2 text-xs font-bold text-indigo-600 hover:text-indigo-800"
                    >
                      Enter Interactive VARC Studio
                      <ArrowRight className="h-3.5 w-3.5" />
                    </Link>
                  ) : (
                    <span className="text-xs font-medium text-slate-400">
                      Available in Phase 6 Expansion
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-slate-50 py-8 text-center text-xs text-slate-500">
        <p>
          {siteConfig.name} — Independent Architecture & Educational Platform. Configurable Codename.
        </p>
      </footer>
    </div>
  );
}
