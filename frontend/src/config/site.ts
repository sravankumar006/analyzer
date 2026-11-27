export interface SectionConfig {
  id: string;
  code: "VARC" | "DILR" | "QA";
  name: string;
  tagline: string;
  description: string;
  status: "active" | "planned";
  color: string;
}

export const siteConfig = {
  name: process.env.NEXT_PUBLIC_APP_NAME || "CAT Intelligence",
  description: "Intelligent, interactive CAT preparation platform for CAT 2027 and future examinations.",
  learningPhilosophy: [
    { step: 1, label: "LEARN", description: "Deconstruct passage structures and argument anatomy." },
    { step: 2, label: "RECOGNIZE", description: "Spot trap patterns and cognitive cues in 15 seconds." },
    { step: 3, label: "APPLY", description: "Execute verified 5-pillar cognitive strategies." },
    { step: 4, label: "ACCELERATE", description: "Sharpen elimination speed and benchmark timing." }
  ],
  sections: [
    {
      id: "varc",
      code: "VARC",
      name: "Verbal Ability & Reading Comprehension",
      tagline: "Macro-reading, trap elimination, and argument mapping",
      description: "Guided Duolingo-style passage breakdowns, Para Jumbles slotting, and Para Summary filters.",
      status: "active",
      color: "indigo"
    },
    {
      id: "dilr",
      code: "DILR",
      name: "Data Interpretation & Logical Reasoning",
      tagline: "Grid solving, caselet analysis, and constraint deduction",
      description: "Interactive matrix solvers, games & tournaments logic, and arrangement analyzers.",
      status: "planned",
      color: "teal"
    },
    {
      id: "qa",
      code: "QA",
      name: "Quantitative Aptitude",
      tagline: "Pattern shortcuts, formula geometry, and rapid approximation",
      description: "Step-by-step arithmetic, algebra, and geometry deduction engines.",
      status: "planned",
      color: "amber"
    }
  ] as SectionConfig[],
  navItems: [
    { label: "Dashboard", href: "/dashboard" },
    { label: "VARC Learning", href: "/learn/varc" },
    { label: "Strategy Bank", href: "/strategies" },
    { label: "Papers & Review", href: "/papers" },
    { label: "Analytics", href: "/analytics" }
  ]
};
