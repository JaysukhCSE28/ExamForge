"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { motion } from "framer-motion";
import { Mail, Lock, User, Eye, EyeOff, Zap, BookOpen } from "lucide-react";
import toast from "react-hot-toast";
import { authApi } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";

const schema = z.object({
  email: z.string().email("Invalid email"),
  username: z.string().min(3, "Min 3 characters").max(30, "Max 30 characters"),
  full_name: z.string().optional(),
  password: z.string().min(8, "Min 8 characters"),
  target_exam: z.enum(["NEET", "GATE"]),
});

export default function RegisterPage() {
  const [showPass, setShowPass] = useState(false);
  const [loading, setLoading] = useState(false);
  const router = useRouter();
  const setAuth = useAuthStore((s) => s.setAuth);

  const { register, handleSubmit, watch, formState: { errors } } = useForm({
    resolver: zodResolver(schema),
    defaultValues: { target_exam: "NEET" },
  });

  const selectedExam = watch("target_exam");

  const onSubmit = async (data: any) => {
    setLoading(true);
    try {
      const res = await authApi.register(data);
      setAuth(res.data.user, res.data.access_token, res.data.refresh_token);
      toast.success("Account created! Welcome to ExamForge 🎉");
      router.push("/dashboard");
    } catch {
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-surface-900 flex items-center justify-center p-4 relative overflow-hidden">
      <div className="absolute inset-0 bg-grid-dark bg-grid" />
      <div className="absolute top-1/3 right-1/4 w-96 h-96 bg-neet-primary/10 rounded-full blur-3xl pointer-events-none" />
      <div className="absolute bottom-1/3 left-1/4 w-80 h-80 bg-brand-500/10 rounded-full blur-3xl pointer-events-none" />

      <motion.div
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="relative w-full max-w-md"
      >
        <div className="text-center mb-8">
          <Link href="/" className="inline-flex items-center gap-2">
            <div className="w-10 h-10 bg-brand-gradient rounded-xl flex items-center justify-center shadow-glow-brand">
              <Zap size={20} className="text-white" />
            </div>
            <span className="font-display text-2xl font-bold text-white">ExamForge</span>
          </Link>
          <p className="mt-3 text-white/50 text-sm">Start your exam preparation journey</p>
        </div>

        <div className="card p-8">
          <h1 className="font-display text-2xl font-semibold text-white mb-6">Create account</h1>

          {/* Exam selector */}
          <div className="grid grid-cols-2 gap-3 mb-6">
            {["NEET", "GATE"].map((exam) => (
              <label
                key={exam}
                className={`relative flex flex-col items-center gap-2 p-4 rounded-xl border-2 cursor-pointer transition-all duration-200 ${
                  selectedExam === exam
                    ? exam === "NEET"
                      ? "border-neet-primary bg-neet-primary/10"
                      : "border-gate-primary bg-gate-primary/10"
                    : "border-white/10 bg-surface-700 hover:border-white/20"
                }`}
              >
                <input {...register("target_exam")} type="radio" value={exam} className="sr-only" />
                <BookOpen
                  size={24}
                  className={exam === "NEET" ? "text-neet-glow" : "text-gate-glow"}
                />
                <span className="font-display font-semibold text-white">{exam}</span>
                <span className="text-xs text-white/40">
                  {exam === "NEET" ? "Medical Entrance" : "Engineering PG"}
                </span>
              </label>
            ))}
          </div>

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div>
              <label className="block text-sm text-white/60 mb-2">Full Name</label>
              <div className="relative">
                <User className="absolute left-3.5 top-1/2 -translate-y-1/2 text-white/30" size={16} />
                <input {...register("full_name")} placeholder="Your name" className="input pl-10" />
              </div>
            </div>

            <div>
              <label className="block text-sm text-white/60 mb-2">Username</label>
              <div className="relative">
                <span className="absolute left-3.5 top-1/2 -translate-y-1/2 text-white/30 font-mono text-sm">@</span>
                <input {...register("username")} placeholder="coolstudent" className="input pl-8" />
              </div>
              {errors.username && <p className="text-accent-red text-xs mt-1">{errors.username.message as string}</p>}
            </div>

            <div>
              <label className="block text-sm text-white/60 mb-2">Email</label>
              <div className="relative">
                <Mail className="absolute left-3.5 top-1/2 -translate-y-1/2 text-white/30" size={16} />
                <input {...register("email")} type="email" placeholder="you@example.com" className="input pl-10" />
              </div>
              {errors.email && <p className="text-accent-red text-xs mt-1">{errors.email.message as string}</p>}
            </div>

            <div>
              <label className="block text-sm text-white/60 mb-2">Password</label>
              <div className="relative">
                <Lock className="absolute left-3.5 top-1/2 -translate-y-1/2 text-white/30" size={16} />
                <input
                  {...register("password")}
                  type={showPass ? "text" : "password"}
                  placeholder="Min 8 characters"
                  className="input pl-10 pr-10"
                />
                <button type="button" onClick={() => setShowPass(!showPass)}
                  className="absolute right-3.5 top-1/2 -translate-y-1/2 text-white/30 hover:text-white/60">
                  {showPass ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
              {errors.password && <p className="text-accent-red text-xs mt-1">{errors.password.message as string}</p>}
            </div>

            <button type="submit" disabled={loading} className="btn-primary w-full mt-2">
              {loading ? (
                <span className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin mx-auto block" />
              ) : "Create Account"}
            </button>
          </form>

          <p className="text-center text-white/40 text-sm mt-6">
            Already have an account?{" "}
            <Link href="/auth/login" className="text-brand-400 hover:text-brand-300 font-medium">
              Sign in
            </Link>
          </p>
        </div>
      </motion.div>
    </div>
  );
}
