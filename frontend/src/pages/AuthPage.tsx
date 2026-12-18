import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { GraduationCap, KeyRound, LogIn, ShieldCheck, UserPlus } from 'lucide-react';
import { apiFetch } from '../api';
import { useAuth } from '../AuthContext';

export function AuthPage() {
  const { login, register } = useAuth();
  const navigate = useNavigate();

  const [mode, setMode] = useState<'login' | 'register' | 'forgot'>('login');
  const [email, setEmail] = useState('');
  const [fullName, setFullName] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState<'student' | 'instructor'>('student');
  const [resetToken, setResetToken] = useState('');
  const [generatedToken, setGeneratedToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [error, setError] = useState('');
  const [info, setInfo] = useState('');
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setInfo('');
    setBusy(true);
    try {
      if (mode === 'login') {
        const u = await login(email, password);
        navigate(u.role === 'admin' ? '/admin' : u.role === 'instructor' ? '/instructor' : '/dashboard');
      } else if (mode === 'register') {
        const u = await register(email, fullName, password, role);
        navigate(u.role === 'instructor' ? '/instructor' : '/dashboard');
      } else if (!generatedToken && !resetToken) {
        const res = await apiFetch<{ message: string; reset_token: string | null }>('/auth/forgot-password', {
          method: 'POST',
          body: JSON.stringify({ email }),
        });
        setInfo(res.message);
        if (res.reset_token) {
          setGeneratedToken(res.reset_token);
          setResetToken(res.reset_token);
        }
      } else {
        const res = await apiFetch<{ message: string }>('/auth/reset-password', {
          method: 'POST',
          body: JSON.stringify({ token: resetToken, new_password: newPassword }),
        });
        setInfo(res.message);
        setGeneratedToken('');
        setResetToken('');
        setNewPassword('');
        setMode('login');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Có lỗi xảy ra');
    } finally {
      setBusy(false);
    }
  };

  const quickLogin = async (demoEmail: string, demoPass: string, dest: string) => {
    setError('');
    setInfo('');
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
        <div className="grid grid-cols-3 bg-slate-100 p-1 rounded-lg border border-slate-200 mb-6">
          <button
            type="button"
            onClick={() => {
              setMode('login');
              setError('');
              setInfo('');
            }}
            className={`py-2 rounded-md text-[13px] font-semibold transition-colors ease-lab flex items-center justify-center gap-1 ${
              mode === 'login' ? 'bg-white text-slate-950 shadow-xs' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <LogIn className="w-3.5 h-3.5" /> Đăng nhập
          </button>
          <button
            type="button"
            onClick={() => {
              setMode('register');
              setError('');
              setInfo('');
            }}
            className={`py-2 rounded-md text-[13px] font-semibold transition-colors ease-lab flex items-center justify-center gap-1 ${
              mode === 'register' ? 'bg-white text-slate-950 shadow-xs' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <UserPlus className="w-3.5 h-3.5" /> Đăng ký
          </button>
          <button
            type="button"
            onClick={() => {
              setMode('forgot');
              setError('');
              setInfo('');
            }}
            className={`py-2 rounded-md text-[13px] font-semibold transition-colors ease-lab flex items-center justify-center gap-1 ${
              mode === 'forgot' ? 'bg-white text-slate-950 shadow-xs' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <KeyRound className="w-3.5 h-3.5" /> Quên MK
          </button>
        </div>

        {error && (
          <div className="mb-4 p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-[13px]">
            {error}
          </div>
        )}
        {info && (
          <div className="mb-4 p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 text-[13px]">
            {info}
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

          {(mode !== 'forgot' || !generatedToken) && (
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
          )}

          {mode !== 'forgot' && (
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
          )}

          {mode === 'forgot' && generatedToken && (
            <>
              <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-[12px] text-slate-700">
                Mã khôi phục (chế độ cục bộ): <code className="font-mono text-[#1D4ED8]">{generatedToken}</code>
              </div>
              <div>
                <label className="block text-[13px] font-medium text-slate-700 mb-1">Mã khôi phục</label>
                <input
                  type="text"
                  required
                  value={resetToken}
                  onChange={(e) => setResetToken(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-lg bg-white border border-slate-300 text-[13px] font-mono text-slate-900"
                />
              </div>
              <div>
                <label className="block text-[13px] font-medium text-slate-700 mb-1">Mật khẩu mới (tối thiểu 6 ký tự)</label>
                <input
                  type="password"
                  required
                  minLength={6}
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-lg bg-white border border-slate-300 text-[14px] text-slate-900"
                />
              </div>
            </>
          )}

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
            {busy
              ? 'Đang xử lý...'
              : mode === 'login'
                ? 'Đăng nhập'
                : mode === 'register'
                  ? 'Tạo tài khoản'
                  : generatedToken
                    ? 'Đặt lại mật khẩu'
                    : 'Lấy mã khôi phục'}
          </button>
        </form>

        <div className="mt-6 pt-5 border-t border-slate-200 space-y-2.5">
          <div className="text-[13px] text-slate-500 text-center">
            Đăng nhập nhanh 3 vai trò trải nghiệm (môi trường local):
          </div>
          <div className="grid grid-cols-3 gap-2">
            <button
              type="button"
              disabled={busy}
              onClick={() => quickLogin('hocvien@tensorlab.vn', '123456', '/dashboard')}
              className="px-2.5 py-2 rounded-lg bg-slate-50 hover:bg-slate-100 border border-slate-200 text-[12px] font-medium text-slate-800 transition-colors ease-lab"
            >
              Học viên
            </button>
            <button
              type="button"
              disabled={busy}
              onClick={() => quickLogin('giangvien@tensorlab.vn', '123456', '/instructor')}
              className="px-2.5 py-2 rounded-lg bg-slate-50 hover:bg-slate-100 border border-slate-200 text-[12px] font-medium text-[#1D4ED8] inline-flex items-center justify-center gap-1 transition-colors ease-lab"
            >
              <GraduationCap className="w-3.5 h-3.5" />
              Giảng viên
            </button>
            <button
              type="button"
              disabled={busy}
              onClick={() => quickLogin('admin@tensorlab.vn', '123456', '/admin')}
              className="px-2.5 py-2 rounded-lg bg-slate-50 hover:bg-slate-100 border border-slate-200 text-[12px] font-medium text-slate-900 inline-flex items-center justify-center gap-1 transition-colors ease-lab"
            >
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-700" />
              Admin
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
