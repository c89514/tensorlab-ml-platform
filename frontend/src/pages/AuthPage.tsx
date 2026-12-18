import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { GraduationCap, LogIn, UserPlus } from 'lucide-react';
import { useAuth } from '../AuthContext';

export function AuthPage() {
  const { login, register } = useAuth();
  const navigate = useNavigate();

  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [email, setEmail] = useState('');
  const [fullName, setFullName] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState<'student' | 'instructor'>('student');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setBusy(true);
    try {
      if (mode === 'login') {
        const u = await login(email, password);
        navigate(u.role === 'instructor' ? '/instructor' : '/dashboard');
      } else {
        const u = await register(email, fullName, password, role);
        navigate(u.role === 'instructor' ? '/instructor' : '/dashboard');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Có lỗi xảy ra');
    } finally {
      setBusy(false);
    }
  };

  const quickLogin = async (demoEmail: string, demoPass: string, dest: string) => {
    setError('');
    setBusy(true);
    try {
      await login(demoEmail, demoPass);
      navigate(dest);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Đăng nhập thất bại');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="min-h-[calc(100vh-64px)] flex items-center justify-center px-4 py-12 bg-[#F6F7F9]">
      <div className="w-full max-w-md bg-white border border-slate-200 rounded-xl p-6 sm:p-8 shadow-sm">
        <div className="flex items-center gap-2 justify-center mb-6">
          <span className="w-2.5 h-2.5 rounded-sm bg-[#1D4ED8]" />
          <span className="text-xl font-extrabold tracking-[-0.03em] text-slate-950">TensorLab</span>
        </div>

        {/* Connected Segmented Control */}
        <div className="grid grid-cols-2 bg-slate-100 p-1 rounded-lg border border-slate-200 mb-6">
          <button
            type="button"
            onClick={() => {
              setMode('login');
              setError('');
            }}
            className={`py-2 rounded-md text-[14px] font-semibold transition-colors ease-lab flex items-center justify-center gap-1.5 ${
              mode === 'login'
                ? 'bg-white text-slate-950 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <LogIn className="w-4 h-4" /> Đăng nhập
          </button>
          <button
            type="button"
            onClick={() => {
              setMode('register');
              setError('');
            }}
            className={`py-2 rounded-md text-[14px] font-semibold transition-colors ease-lab flex items-center justify-center gap-1.5 ${
              mode === 'register'
                ? 'bg-white text-slate-950 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <UserPlus className="w-4 h-4" /> Đăng ký
          </button>
        </div>

        {error && (
          <div className="mb-4 p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-[13px]">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          {mode === 'register' && (
            <div>
              <label className="block text-[13px] font-medium text-slate-700 mb-1">Họ và tên</label>
              <input
                type="text"
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Nguyễn Văn An"
                className="w-full px-3.5 py-2.5 rounded-lg bg-white border border-slate-300 text-[14px] text-slate-900 focus:outline-none focus:border-[#1D4ED8]"
              />
            </div>
          )}

          <div>
            <label className="block text-[13px] font-medium text-slate-700 mb-1">Email</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="hocvien@tensorlab.vn"
              className="w-full px-3.5 py-2.5 rounded-lg bg-white border border-slate-300 text-[14px] text-slate-900 focus:outline-none focus:border-[#1D4ED8]"
            />
          </div>

          <div>
            <label className="block text-[13px] font-medium text-slate-700 mb-1">Mật khẩu</label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="w-full px-3.5 py-2.5 rounded-lg bg-white border border-slate-300 text-[14px] text-slate-900 focus:outline-none focus:border-[#1D4ED8]"
            />
          </div>

          {mode === 'register' && (
            <div>
              <label className="block text-[13px] font-medium text-slate-700 mb-1">Vai trò</label>
              <select
                value={role}
                onChange={(e) => setRole(e.target.value as 'student' | 'instructor')}
                className="w-full px-3.5 py-2.5 rounded-lg bg-white border border-slate-300 text-[14px] text-slate-900 focus:outline-none focus:border-[#1D4ED8]"
              >
                <option value="student">Học viên</option>
                <option value="instructor">Giảng viên</option>
              </select>
            </div>
          )}

          <button
            type="submit"
            disabled={busy}
            className="w-full py-2.5 rounded-lg font-semibold text-[14px] bg-[#1D4ED8] hover:bg-[#1E40AF] text-white transition-colors ease-lab disabled:opacity-50"
          >
            {busy ? 'Đang xử lý...' : mode === 'login' ? 'Đăng nhập' : 'Tạo tài khoản'}
          </button>
        </form>

        <div className="mt-6 pt-5 border-t border-slate-200 space-y-2.5">
          <div className="text-[13px] text-slate-500 text-center">
            Đăng nhập nhanh tài khoản trải nghiệm:
          </div>
          <div className="grid grid-cols-2 gap-2.5">
            <button
              type="button"
              disabled={busy}
              onClick={() => quickLogin('hocvien@tensorlab.vn', '123456', '/dashboard')}
              className="px-3 py-2 rounded-lg bg-slate-50 hover:bg-slate-100 border border-slate-200 text-[13px] font-medium text-slate-800 transition-colors ease-lab"
            >
              Demo Học viên
            </button>
            <button
              type="button"
              disabled={busy}
              onClick={() => quickLogin('giangvien@tensorlab.vn', '123456', '/instructor')}
              className="px-3 py-2 rounded-lg bg-slate-50 hover:bg-slate-100 border border-slate-200 text-[13px] font-medium text-[#1D4ED8] inline-flex items-center justify-center gap-1.5 transition-colors ease-lab"
            >
              <GraduationCap className="w-4 h-4" />
              Demo Giảng viên
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
