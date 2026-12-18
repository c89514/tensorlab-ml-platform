import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { KeyRound, User as UserIcon } from 'lucide-react';
import { apiFetch } from '../api';
import { useAuth } from '../AuthContext';

export function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [oldPassword, setOldPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');

  if (!user) {
    return (
      <div className="max-w-xl mx-auto px-4 py-16 text-center space-y-3">
        <p className="text-[15px] text-slate-600">Vui lòng đăng nhập để quản lý hồ sơ cá nhân.</p>
        <Link to="/auth" className="inline-block px-4 py-2 rounded-lg bg-[#1D4ED8] text-white text-[14px] font-semibold">
          Đăng nhập
        </Link>
      </div>
    );
  }

  const handleUpdateProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg('');
    setErr('');
    try {
      await apiFetch('/auth/profile', {
        method: 'PUT',
        body: JSON.stringify({ full_name: fullName }),
      });
      await refreshUser();
      setMsg('Đã cập nhật họ tên thành công.');
    } catch (ex) {
      setErr(ex instanceof Error ? ex.message : 'Cập nhật thất bại.');
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg('');
    setErr('');
    try {
      const res = await apiFetch<{ message: string }>('/auth/change-password', {
        method: 'POST',
        body: JSON.stringify({ old_password: oldPassword, new_password: newPassword }),
      });
      setOldPassword('');
      setNewPassword('');
      setMsg(res.message);
    } catch (ex) {
      setErr(ex instanceof Error ? ex.message : 'Đổi mật khẩu thất bại.');
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      <div className="pb-4 border-b border-slate-200">
        <h1 className="text-[24px] font-bold text-slate-950">Hồ sơ cá nhân &amp; bảo mật</h1>
        <p className="text-[14px] text-slate-600 mt-1">
          {user.email} · Vai trò: <strong className="text-slate-900">{user.role}</strong> · {user.xp} XP
        </p>
      </div>

      {msg && <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 text-[13px]">{msg}</div>}
      {err && <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-[13px]">{err}</div>}

      <div className="grid md:grid-cols-2 gap-6">
        <form onSubmit={handleUpdateProfile} className="bg-white border border-slate-200 rounded-xl p-6 space-y-4">
          <h2 className="text-[16px] font-bold text-slate-950 flex items-center gap-2">
            <UserIcon className="w-4 h-4 text-[#1D4ED8]" /> Thông tin tài khoản
          </h2>
          <div>
            <label className="block text-[13px] font-medium text-slate-700 mb-1">Họ và tên</label>
            <input
              type="text"
              required
              minLength={2}
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="w-full px-3.5 py-2.5 rounded-lg bg-slate-50 border border-slate-300 text-[14px] text-slate-900"
            />
          </div>
          <button
            type="submit"
            className="px-4 py-2 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white text-[13px] font-semibold transition-colors ease-lab"
          >
            Lưu thay đổi
          </button>
        </form>

        <form onSubmit={handleChangePassword} className="bg-white border border-slate-200 rounded-xl p-6 space-y-4">
          <h2 className="text-[16px] font-bold text-slate-950 flex items-center gap-2">
            <KeyRound className="w-4 h-4 text-[#1D4ED8]" /> Đổi mật khẩu
          </h2>
          <div>
            <label className="block text-[13px] font-medium text-slate-700 mb-1">Mật khẩu hiện tại</label>
            <input
              type="password"
              required
              value={oldPassword}
              onChange={(e) => setOldPassword(e.target.value)}
              className="w-full px-3.5 py-2.5 rounded-lg bg-slate-50 border border-slate-300 text-[14px] text-slate-900"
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
              className="w-full px-3.5 py-2.5 rounded-lg bg-slate-50 border border-slate-300 text-[14px] text-slate-900"
            />
          </div>
          <button
            type="submit"
            className="px-4 py-2 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-[13px] font-semibold transition-colors ease-lab"
          >
            Cập nhật mật khẩu
          </button>
        </form>
      </div>
    </div>
  );
}
