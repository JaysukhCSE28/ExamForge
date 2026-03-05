'use client'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { motion } from 'framer-motion'
import toast from 'react-hot-toast'
import { authAPI } from '@/lib/api'
import { useAuthStore } from '@/lib/store'
import { Settings, User, Target } from 'lucide-react'

export default function SettingsPage() {
  const { user, updateUser } = useAuthStore()
  const [loading, setLoading] = useState(false)
  const { register, handleSubmit } = useForm({
    defaultValues: { full_name: user?.full_name || '', target_exam: user?.target_exam || 'NEET' },
  })

  const onSubmit = async (data: any) => {
    setLoading(true)
    try {
      const res = await authAPI.updateMe(data)
      updateUser(res.data)
      toast.success('Settings saved!')
    } catch {
      toast.error('Failed to save')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="p-6 md:p-8 max-w-2xl">
      <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} className="mb-8">
        <h1 className="font-display text-3xl font-bold text-slate-100 flex items-center gap-3">
          <Settings className="w-7 h-7 text-brand-400" /> Settings
        </h1>
      </motion.div>
      <div className="card p-6">
        <h3 className="font-semibold text-slate-200 mb-5 flex items-center gap-2">
          <User className="w-4 h-4" /> Profile Settings
        </h3>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="label">Full Name</label>
            <input {...register('full_name')} className="input" placeholder="Your full name" />
          </div>
          <div>
            <label className="label">Target Exam</label>
            <select {...register('target_exam')} className="input">
              <option value="NEET">NEET (Medical)</option>
              <option value="GATE">GATE (Engineering)</option>
            </select>
          </div>
          <div>
            <label className="label">Email (read-only)</label>
            <input value={user?.email || ''} disabled className="input opacity-60" />
          </div>
          <button type="submit" disabled={loading} className="btn-primary">
            {loading ? 'Saving...' : 'Save Changes'}
          </button>
        </form>
      </div>
      <div className="card p-6 mt-4">
        <h3 className="font-semibold text-slate-200 mb-3 flex items-center gap-2">
          <Target className="w-4 h-4 text-brand-400" /> Adaptive Learning
        </h3>
        <div className="space-y-2 text-sm">
          <div className="flex justify-between">
            <span className="text-slate-400">Difficulty Level</span>
            <span className="text-slate-200 font-medium">Level {user?.current_difficulty_level}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-400">Accuracy</span>
            <span className="text-slate-200 font-medium">{((user?.overall_accuracy || 0) * 100).toFixed(1)}%</span>
          </div>
        </div>
      </div>
    </div>
  )
}
