"use client";
import Link from "next/link";
import { useRouter, usePathname } from "next/navigation";
import { Zap, LayoutDashboard, BookOpen, BarChart2, Settings, LogOut, Shield } from "lucide-react";
import { useAuthStore } from "@/store/authStore";
import toast from "react-hot-toast";

const NAV_ITEMS = [
  { href: "/dashboard", icon: LayoutDashboard, label: "Dashboard" },
  { href: "/exam/start", icon: BookOpen, label: "Take Exam" },
  { href: "/analytics", icon: BarChart2, label: "Analytics" },
];

export default function Navbar() {
  const { user, clearAuth } = useAuthStore();
  const router = useRouter();
  const pathname = usePathname();

  const handleLogout = () => {
    clearAuth();
    toast.success("Logged out");
    router.push("/auth/login");
  };

  return (
    <nav className="border-b border-white/[0.06] bg-surface-800/80 backdrop-blur-xl sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link href="/dashboard" className="flex items-center gap-2">
            <div className="w-8 h-8 bg-brand-gradient rounded-lg flex items-center justify-center">
              <Zap size={16} className="text-white" />
            </div>
            <span className="font-display font-bold text-white">ExamForge</span>
            <span className={`badge text-xs ml-1 ${
              user?.target_exam === "NEET" ? "badge-neet" : "badge-gate"
            }`}>
              {user?.target_exam}
            </span>
          </Link>

          {/* Nav items */}
          <div className="hidden md:flex items-center gap-1">
            {NAV_ITEMS.map((item) => {
              const active = pathname === item.href || pathname.startsWith(item.href + "/");
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
                    active
                      ? "bg-brand-500/20 text-brand-400 border border-brand-500/30"
                      : "text-white/50 hover:text-white hover:bg-white/[0.06]"
                  }`}
                >
                  <item.icon size={15} />
                  {item.label}
                </Link>
              );
            })}
            {user?.is_admin && (
              <Link href="/admin" className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium text-accent-purple/80 hover:text-accent-purple hover:bg-accent-purple/10 transition-all">
                <Shield size={15} />
                Admin
              </Link>
            )}
          </div>

          {/* User menu */}
          <div className="flex items-center gap-3">
            <div className="hidden sm:flex items-center gap-2">
              <div className="w-8 h-8 rounded-full bg-brand-gradient flex items-center justify-center text-sm font-bold text-white">
                {(user?.username || "U")[0].toUpperCase()}
              </div>
              <div className="hidden md:block">
                <p className="text-sm font-medium text-white leading-none">{user?.username}</p>
                <p className="text-xs text-white/40 mt-0.5">Level {user?.current_level}</p>
              </div>
            </div>
            <button onClick={handleLogout}
              className="w-8 h-8 rounded-lg bg-surface-600 hover:bg-accent-red/20 flex items-center justify-center text-white/40 hover:text-accent-red transition-all">
              <LogOut size={14} />
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
}
