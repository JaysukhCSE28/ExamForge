"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import {
  Trophy, CheckCircle2, XCircle, MinusCircle, Target,
  BarChart2, ArrowLeft, Brain, Zap
} from "lucide-react";
import {
  PieChart, Pie, Cell, ResponsiveContainer, Tooltip,
  RadialBarChart, RadialBar
} from "recharts";
import { examApi, aiApi } from "@/lib/api";
import Navbar from "@/components/dashboard/Navbar";

export default function ResultPage({ params }: { params: { id: string } }) {
  const router = useRouter();
  const [result, setResult] = useState<any>(null);
  const [aiExplanation, setAiExplanation] = useState<Record<number, any>>({});
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"overview" | "details">("overview");

  useEffect(() => {
    examApi.getResult(Number(params.id))
      .then(res => setResult(res.data))
      .finally(() => setLoading(false));
  }, [params.id]);

  if (loading) return (
    <div className="min-h-screen bg-surface-900 flex items-center justify-center">
      <div className="w-10 h-10 border-2 border-brand-500/30 border-t-brand-500 rounded-full animate-spin" />
    </div>
  );

  if (!result) return null;

  const pieData = [
    { name: "Correct", value: result.correct_count, color: "#00e5a0" },
    { name: "Wrong", value: result.incorrect_count, color: "#f43f5e" },
    { name: "Skipped", value: result.unattempted_count, color: "#ffffff20" },
  ];

  const scorePercent = result.total_marks > 0
    ? Math.round((result.obtained_marks / result.total_marks) * 100)
    : 0;

  const getGrade = (pct: number) => {
    if (pct >= 90) return { grade: "A+", label: "Outstanding!", color: "text-accent-green" };
    if (pct >= 75) return { grade: "A", label: "Excellent!", color: "text-accent-green" };
    if (pct >= 60) return { grade: "B", label: "Good job!", color: "text-brand-400" };
    if (pct >= 45) return { grade: "C", label: "Keep practicing", color: "text-accent-amber" };
    return { grade: "D", label: "Needs improvement", color: "text-accent-red" };
  };

  const { grade, label, color } = getGrade(scorePercent);

  return (
    <div className="min-h-screen bg-surface-900">
      <Navbar />
      <main className="max-w-6xl mx-auto px-4 py-8">
        {/* Header */}
        <div className="flex items-center gap-4 mb-8">
          <button onClick={() => router.push("/dashboard")}
            className="p-2 rounded-xl hover:bg-white/10 text-white/50 hover:text-white transition-colors">
            <ArrowLeft size={20} />
          </button>
          <div>
            <h1 className="font-display text-2xl font-bold text-white">Exam Result</h1>
            <p className="text-white/40 text-sm">{result.exam_type} Mock Exam</p>
          </div>
        </div>

        {/* Score Hero */}
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          className="card p-8 mb-6 text-center relative overflow-hidden"
        >
          <div className="absolute inset-0 bg-brand-gradient opacity-5" />
          <Trophy className="mx-auto text-accent-amber mb-3" size={40} />
          <div className="flex items-end justify-center gap-3 mb-2">
            <span className={`font-display text-7xl font-black ${color}`}>{grade}</span>
            <span className="font-display text-2xl text-white/40 mb-2">{scorePercent}%</span>
          </div>
          <p className="text-white/60 mb-4">{label}</p>
          <div className="flex items-center justify-center gap-2">
            <span className="font-mono text-2xl font-bold text-white">{result.obtained_marks}</span>
            <span className="text-white/30">/</span>
            <span className="font-mono text-white/50">{result.total_marks}</span>
            <span className="text-white/30 text-sm ml-1">marks</span>
          </div>
          {result.percentile_estimate && (
            <div className="mt-4 inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-brand-500/10 border border-brand-500/20">
              <Target size={14} className="text-brand-400" />
              <span className="text-brand-400 text-sm font-medium">
                ~{result.percentile_estimate}th Percentile
              </span>
            </div>
          )}
        </motion.div>

        <div className="grid lg:grid-cols-3 gap-6 mb-6">
          {/* Stats */}
          <div className="lg:col-span-2 grid grid-cols-3 gap-4">
            {[
              { icon: <CheckCircle2 className="text-accent-green" />, label: "Correct", value: result.correct_count, color: "text-accent-green" },
              { icon: <XCircle className="text-accent-red" />, label: "Incorrect", value: result.incorrect_count, color: "text-accent-red" },
              { icon: <MinusCircle className="text-white/40" />, label: "Skipped", value: result.unattempted_count, color: "text-white/60" },
            ].map((item) => (
              <motion.div key={item.label} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
                className="card p-5 text-center">
                <div className="flex justify-center mb-2">{item.icon}</div>
                <p className={`font-display text-3xl font-bold ${item.color}`}>{item.value}</p>
                <p className="text-white/40 text-sm">{item.label}</p>
              </motion.div>
            ))}
          </div>

          {/* Pie Chart */}
          <div className="card p-5">
            <h3 className="font-display font-semibold text-white text-sm mb-3 text-center">Distribution</h3>
            <ResponsiveContainer width="100%" height={160}>
              <PieChart>
                <Pie data={pieData} cx="50%" cy="50%" innerRadius={45} outerRadius={70}
                  dataKey="value" stroke="none">
                  {pieData.map((entry, i) => <Cell key={i} fill={entry.color} />)}
                </Pie>
                <Tooltip
                  contentStyle={{ background: "#1a2235", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 12 }}
                />
              </PieChart>
            </ResponsiveContainer>
            <div className="flex justify-center gap-3 text-xs">
              {pieData.map(d => (
                <div key={d.name} className="flex items-center gap-1">
                  <div className="w-2 h-2 rounded-full" style={{ background: d.color }} />
                  <span className="text-white/40">{d.name}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Subject Results */}
        {result.subject_results && Object.keys(result.subject_results).length > 0 && (
          <div className="card p-6 mb-6">
            <h2 className="font-display font-semibold text-white mb-4">Subject-wise Performance</h2>
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {Object.entries(result.subject_results).map(([subject, data]: [string, any]) => {
                const subjectPct = data.total > 0 ? Math.round((data.correct / data.total) * 100) : 0;
                return (
                  <div key={subject} className="bg-surface-700/50 rounded-xl p-4">
                    <p className="font-medium text-white mb-1">{subject}</p>
                    <p className="text-xs text-white/40 mb-3">
                      {data.correct}/{data.total} correct
                    </p>
                    <div className="h-2 bg-surface-600 rounded-full overflow-hidden">
                      <div
                        className={`h-full rounded-full transition-all ${
                          subjectPct >= 70 ? "bg-accent-green" :
                          subjectPct >= 50 ? "bg-brand-500" : "bg-accent-red"
                        }`}
                        style={{ width: `${subjectPct}%` }}
                      />
                    </div>
                    <p className={`text-sm font-mono font-bold mt-2 ${
                      subjectPct >= 70 ? "text-accent-green" :
                      subjectPct >= 50 ? "text-brand-400" : "text-accent-red"
                    }`}>{subjectPct}%</p>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Actions */}
        <div className="flex flex-wrap gap-3">
          <button onClick={() => router.push("/exam/start")} className="btn-primary flex items-center gap-2">
            <Zap size={16} />
            Take Another Exam
          </button>
          <button onClick={() => router.push("/analytics")} className="btn-secondary flex items-center gap-2">
            <BarChart2 size={16} />
            View Analytics
          </button>
          <button onClick={() => router.push("/dashboard")} className="btn-secondary flex items-center gap-2">
            <ArrowLeft size={16} />
            Dashboard
          </button>
        </div>
      </main>
    </div>
  );
}
