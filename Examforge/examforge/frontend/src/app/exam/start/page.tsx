"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { Clock, Target, Brain, Zap, ChevronRight, Info } from "lucide-react";
import toast from "react-hot-toast";
import { examApi } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { useExamStore } from "@/store/examStore";
import Navbar from "@/components/dashboard/Navbar";

const NEET_INFO = {
  total: 180,
  duration: 200,
  subjects: { Physics: 45, Chemistry: 45, Biology: 90 },
  marking: "+4 correct / -1 wrong",
  color: "neet",
};

const GATE_INFO = {
  total: 65,
  duration: 180,
  subjects: { "General Aptitude": 10, "Core Subject": 55 },
  marking: "1 or 2 marks / partial negative",
  color: "gate",
};

export default function StartExamPage() {
  const { user } = useAuthStore();
  const { initExam } = useExamStore();
  const router = useRouter();
  const [examType, setExamType] = useState<"NEET" | "GATE">(user?.target_exam || "NEET");
  const [diffLevel, setDiffLevel] = useState<number | null>(null); // null = adaptive
  const [loading, setLoading] = useState(false);

  const info = examType === "NEET" ? NEET_INFO : GATE_INFO;
  const isNeet = examType === "NEET";

  const handleStart = async () => {
    setLoading(true);
    try {
      const res = await examApi.startExam({
        exam_type: examType,
        difficulty_level: diffLevel,
      });
      const session = res.data;
      initExam(session.id, session.exam_type, session.questions, session.duration_minutes);
      router.push(`/exam/${session.id}`);
    } catch {
      toast.error("Could not start exam. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const DIFFICULTY_OPTIONS = [
    { level: null, label: "Adaptive", desc: "AI picks based on your level", icon: "🧠" },
    { level: 1, label: "Very Easy", desc: "Basic concepts", icon: "🌱" },
    { level: 2, label: "Easy", desc: "Foundational", icon: "📗" },
    { level: 3, label: "Moderate", desc: "Standard exam level", icon: "📘" },
    { level: 4, label: "Hard", desc: "Exam challenger", icon: "📙" },
    { level: 5, label: "Expert", desc: "Max difficulty", icon: "🔥" },
  ];

  return (
    <div className="min-h-screen bg-surface-900">
      <Navbar />
      <main className="max-w-3xl mx-auto px-4 py-10">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
          <h1 className="font-display text-3xl font-bold text-white mb-2">Configure Your Exam</h1>
          <p className="text-white/50 mb-8">Choose your exam type and difficulty</p>

          {/* Exam Type Toggle */}
          <div className="card p-1.5 mb-6 flex gap-1.5">
            {(["NEET", "GATE"] as const).map((type) => (
              <button
                key={type}
                onClick={() => setExamType(type)}
                className={`flex-1 py-3 px-4 rounded-xl font-display font-semibold text-sm transition-all duration-200 ${
                  examType === type
                    ? type === "NEET"
                      ? "bg-neet-primary text-white shadow-glow-green"
                      : "bg-gate-primary text-white shadow-glow-purple"
                    : "text-white/50 hover:text-white"
                }`}
              >
                {type}
              </button>
            ))}
          </div>

          {/* Exam Info Card */}
          <div className={`card p-6 mb-6 border ${isNeet ? "border-neet-primary/20" : "border-gate-primary/20"}`}>
            <h2 className="font-display font-semibold text-white mb-4 flex items-center gap-2">
              <Info size={16} className={isNeet ? "text-neet-glow" : "text-gate-glow"} />
              {examType} Pattern
            </h2>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-white/40 text-xs mb-1">Total Questions</p>
                <p className="text-white font-semibold font-mono">{info.total}</p>
              </div>
              <div>
                <p className="text-white/40 text-xs mb-1">Duration</p>
                <p className="text-white font-semibold font-mono">{info.duration} min</p>
              </div>
              <div className="col-span-2">
                <p className="text-white/40 text-xs mb-1">Marking Scheme</p>
                <p className="text-white font-medium">{info.marking}</p>
              </div>
              <div className="col-span-2">
                <p className="text-white/40 text-xs mb-2">Subject Distribution</p>
                <div className="flex flex-wrap gap-2">
                  {Object.entries(info.subjects).map(([subj, count]) => (
                    <span key={subj} className={`badge ${isNeet ? "badge-neet" : "badge-gate"}`}>
                      {subj}: {count}Q
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Difficulty Selection */}
          <div className="mb-8">
            <h2 className="font-display font-semibold text-white mb-3 flex items-center gap-2">
              <Brain size={16} className="text-brand-400" />
              Difficulty Level
            </h2>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              {DIFFICULTY_OPTIONS.map((opt) => (
                <button
                  key={String(opt.level)}
                  onClick={() => setDiffLevel(opt.level)}
                  className={`p-4 rounded-xl border-2 text-left transition-all duration-200 ${
                    diffLevel === opt.level
                      ? "border-brand-500 bg-brand-500/10"
                      : "border-white/10 bg-surface-700/50 hover:border-white/20"
                  }`}
                >
                  <span className="text-xl">{opt.icon}</span>
                  <p className="font-semibold text-white text-sm mt-2">{opt.label}</p>
                  <p className="text-white/40 text-xs mt-0.5">{opt.desc}</p>
                </button>
              ))}
            </div>
          </div>

          {/* Start Button */}
          <button
            onClick={handleStart}
            disabled={loading}
            className={`w-full py-4 rounded-xl font-display font-bold text-lg flex items-center justify-center gap-3 transition-all duration-300 ${
              isNeet ? "btn-neet" : "btn-gate"
            }`}
          >
            {loading ? (
              <span className="w-6 h-6 border-2 border-white/30 border-t-white rounded-full animate-spin" />
            ) : (
              <>
                <Zap size={20} />
                Start {examType} Exam
                <ChevronRight size={20} />
              </>
            )}
          </button>

          <p className="text-center text-white/30 text-xs mt-4">
            Your answers are auto-saved · Timer starts immediately
          </p>
        </motion.div>
      </main>
    </div>
  );
}
