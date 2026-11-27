"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { siteConfig } from "@/config/site";
import { BookOpen, Compass, Award, FileText, BarChart2, Shield } from "lucide-react";

export function Navbar() {
  const pathname = usePathname();

  const navIcons = {
    "/dashboard": BarChart2,
    "/learn/varc": BookOpen,
    "/strategies": Compass,
    "/papers": FileText,
    "/analytics": Award
  };

  return (
    <header className="sticky top-0 z-50 w-full border-b border-slate-200 bg-white/90 backdrop-blur-md">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <div className="flex items-center gap-8">
          <Link href="/" className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-600 font-bold text-white shadow-sm">
              CI
            </div>
            <div className="flex flex-col">
              <span className="text-lg font-bold tracking-tight text-slate-900">
                {siteConfig.name}
              </span>
              <span className="text-[10px] font-medium tracking-wide text-indigo-600 uppercase">
                CAT 2027 Engine
              </span>
            </div>
          </Link>

          <nav className="hidden md:flex items-center gap-1">
            {siteConfig.navItems.map((item) => {
              const isActive = pathname === item.href || pathname?.startsWith(item.href + "/");
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`inline-flex items-center gap-2 rounded-lg px-3 py-1.5 text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-indigo-50 text-indigo-700"
                      : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                  }`}
                >
                  {item.label}
                </Link>
              );
            })}
          </nav>
        </div>

        <div className="flex items-center gap-3">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700 border border-emerald-200">
            <Shield className="h-3.5 w-3.5" />
            Vetted Pedagogical Bank
          </span>
          <div className="h-8 w-8 rounded-full bg-slate-200 flex items-center justify-center font-bold text-xs text-slate-700">
            A
          </div>
        </div>
      </div>
    </header>
  );
}
