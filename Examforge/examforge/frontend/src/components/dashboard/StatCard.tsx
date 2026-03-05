interface StatCardProps {
  icon: React.ReactNode;
  label: string;
  value: string | number;
  sub?: string;
  trend?: number;
}

export default function StatCard({ icon, label, value, sub, trend }: StatCardProps) {
  return (
    <div className="card-hover p-5 relative overflow-hidden">
      <div className="flex items-start justify-between mb-3">
        <div className="w-10 h-10 rounded-xl bg-surface-600 flex items-center justify-center">
          {icon}
        </div>
        {trend !== undefined && (
          <span className={`text-xs font-mono font-semibold px-2 py-0.5 rounded-lg ${
            trend >= 0 ? "text-accent-green bg-accent-green/10" : "text-accent-red bg-accent-red/10"
          }`}>
            {trend >= 0 ? "+" : ""}{trend}%
          </span>
        )}
      </div>
      <p className="font-display text-2xl font-bold text-white">{value}</p>
      <p className="text-white/70 text-sm font-medium mt-0.5">{label}</p>
      {sub && <p className="text-white/35 text-xs mt-0.5">{sub}</p>}
    </div>
  );
}
