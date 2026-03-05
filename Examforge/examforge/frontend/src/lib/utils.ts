import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatTime(seconds: number): string {
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = seconds % 60
  if (h > 0) return `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
}

export function getDifficultyLabel(level: number): string {
  const labels: Record<number, string> = {
    1: 'Very Easy', 2: 'Easy', 3: 'Moderate', 4: 'Exam Level', 5: 'Hard',
  }
  return labels[level] || 'Unknown'
}

export function getDifficultyColor(level: number): string {
  const colors: Record<number, string> = {
    1: 'text-emerald-400 bg-emerald-400/10',
    2: 'text-green-400 bg-green-400/10',
    3: 'text-yellow-400 bg-yellow-400/10',
    4: 'text-orange-400 bg-orange-400/10',
    5: 'text-red-400 bg-red-400/10',
  }
  return colors[level] || 'text-slate-400 bg-slate-400/10'
}

export function getAccuracyColor(pct: number): string {
  if (pct >= 75) return 'text-emerald-400'
  if (pct >= 50) return 'text-yellow-400'
  return 'text-red-400'
}

export function truncate(str: string, n: number): string {
  return str.length > n ? str.slice(0, n) + '…' : str
}
