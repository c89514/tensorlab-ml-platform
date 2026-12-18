import React, { useEffect, useState } from 'react';
import { Plus, ShieldCheck, Trash2 } from 'lucide-react';
import { apiFetch } from '../api';
import { useAuth } from '../AuthContext';
import { User } from '../types';

interface RecommenderEval {
  summary: {
    adaptive_precision_at_5: number;
    random_precision_at_5: number;
    adaptive_prereq_compliance: number;
    random_prereq_compliance: number;
    adaptive_solved_leak_rate: number;
    random_solved_leak_rate: number;
  };
  profiles: {
    profile: string;
    adaptive: { precision_at_5: number; prereq_compliance: number; solved_leak_rate: number };
    random_baseline: { precision_at_5: number; prereq_compliance: number; solved_leak_rate: number };
  }[];
}

export function AdminPage() {
  const { user } = useAuth();
  const [users, setUsers] = useState<User[]>([]);
  const [recEval, setRecEval] = useState<RecommenderEval | null>(null);
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');

  // Create new instructor/admin/student form
  const [newEmail, setNewEmail] = useState('');
  const [newName, setNewName] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [newRole, setNewRole] = useState<'instructor' | 'admin' | 'student'>('instructor');

  const loadData = () => {
    if (!user || user.role !== 'admin') return;
    apiFetch<User[]>('/admin/users').then(setUsers).catch(() => {});
    apiFetch<RecommenderEval>('/analytics/recommender-eval').then(setRecEval).catch(() => {});
  };

  useEffect(() => {
    loadData();
  }, [user]);

  if (!user || user.role !== 'admin') {
    return (
      <div className="max-w-2xl mx-auto px-4 py-16 text-center space-y-3">
        <ShieldCheck className="w-10 h-10 text-[#1D4ED8] mx-auto" />
        <h1 className="text-[22px] font-bold text-slate-950">Khu vực dành riêng cho Quản trị viên</h1>
        <p className="text-[14px] text-slate-600">
          Vui lòng đăng nhập bằng tài khoản Quản trị viên (`admin@tensorlab.vn`) để quản lý người dùng và phân quyền hệ thống.
        </p>
      </div>
    );
  }

  const handleRoleChange = async (userId: number, role: string) => {
    setMsg('');
    setErr('');
    try {
      await apiFetch(`/admin/users/${userId}/role`, {
        method: 'PATCH',
        body: JSON.stringify({ role }),
      });
      setMsg('Đã cập nhật vai trò người dùng.');
      loadData();
    } catch (ex) {
      setErr(ex instanceof Error ? ex.message : 'Lỗi cập nhật vai trò.');
    }
  };

  const handleDeleteUser = async (userId: number) => {
    setMsg('');
    setErr('');
    try {
      await apiFetch(`/admin/users/${userId}`, { method: 'DELETE' });
      setMsg('Đã xóa người dùng.');
      loadData();
    } catch (ex) {
      setErr(ex instanceof Error ? ex.message : 'Lỗi xóa người dùng.');
    }
  };

  const handleCreateUser = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg('');
    setErr('');
    try {
      await apiFetch('/admin/users', {
        method: 'POST',
        body: JSON.stringify({
          email: newEmail,
          full_name: newName,
          password: newPassword,
          role: newRole,
        }),
      });
      setNewEmail('');
      setNewName('');
      setNewPassword('');
      setMsg(`Đã tạo tài khoản ${newRole} thành công.`);
      loadData();
    } catch (ex) {
      setErr(ex instanceof Error ? ex.message : 'Không thể tạo tài khoản.');
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      <div className="pb-4 border-b border-slate-200">
        <h1 className="text-[24px] sm:text-[28px] font-bold text-slate-950">
          Bảng điều khiển Quản trị hệ thống
        </h1>
        <p className="text-[14px] text-slate-600 mt-1">
          Quản lý tài khoản 3 vai trò (Học viên, Giảng viên, Quản trị) và kiểm định chất lượng động cơ gợi ý.
        </p>
      </div>

      {msg && <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 text-[13px]">{msg}</div>}
      {err && <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-[13px]">{err}</div>}

      <form onSubmit={handleCreateUser} className="bg-white border border-slate-200 rounded-xl p-6 space-y-4">
        <h2 className="text-[16px] font-bold text-slate-950 flex items-center gap-1.5">
          <Plus className="w-4 h-4 text-[#1D4ED8]" /> Cấp tài khoản Giảng viên / Quản trị viên mới
        </h2>
        <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-3">
          <input
            type="text"
            required
            placeholder="Họ và tên"
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
          />
          <input
            type="email"
            required
            placeholder="Email (vd: gv2@tensorlab.vn)"
            value={newEmail}
            onChange={(e) => setNewEmail(e.target.value)}
            className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
          />
          <input
            type="password"
            required
            minLength={6}
            placeholder="Mật khẩu (>= 6 ký tự)"
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
          />
          <select
            value={newRole}
            onChange={(e) => setNewRole(e.target.value as 'instructor' | 'admin' | 'student')}
            className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
          >
            <option value="instructor">Giảng viên (instructor)</option>
            <option value="admin">Quản trị viên (admin)</option>
            <option value="student">Học viên (student)</option>
          </select>
          <button
            type="submit"
            className="px-4 py-2 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white font-semibold text-[13px] transition-colors ease-lab"
          >
            Tạo tài khoản
          </button>
        </div>
      </form>

      <div className="bg-white border border-slate-200 rounded-xl p-6">
        <h2 className="text-[16px] font-bold text-slate-950 mb-3">
          Quản lý tài khoản người dùng ({users.length})
        </h2>
        <div className="overflow-x-auto">
          <table className="w-full text-[13px] text-left tabular-nums">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500 font-semibold">
                <th className="py-2.5">ID</th>
                <th className="py-2.5">Họ tên</th>
                <th className="py-2.5">Email</th>
                <th className="py-2.5">XP</th>
                <th className="py-2.5">Vai trò</th>
                <th className="py-2.5 text-right">Thao tác</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="py-3 text-slate-500">{u.id}</td>
                  <td className="py-3 font-semibold text-slate-950">{u.full_name}</td>
                  <td className="py-3 font-mono text-slate-600">{u.email}</td>
                  <td className="py-3 font-semibold text-[#1D4ED8]">{u.xp}</td>
                  <td className="py-3">
                    <select
                      value={u.role}
                      disabled={u.id === user.id}
                      onChange={(e) => handleRoleChange(u.id, e.target.value)}
                      className="px-2.5 py-1 rounded-md bg-slate-50 border border-slate-300 text-[12px] text-slate-900 disabled:opacity-60"
                    >
                      <option value="student">student (Học viên)</option>
                      <option value="instructor">instructor (Giảng viên)</option>
                      <option value="admin">admin (Quản trị)</option>
                    </select>
                  </td>
                  <td className="py-3 text-right">
                    {u.id !== user.id && (
                      <button
                        type="button"
                        onClick={() => handleDeleteUser(u.id)}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-slate-100 transition-colors ease-lab"
                        title="Xóa người dùng"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {recEval && (
        <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-4">
          <div>
            <h2 className="text-[16px] font-bold text-slate-950">
              Đánh giá Mô hình Đề xuất Thích ứng so với Baseline Ngẫu nhiên
            </h2>
            <p className="text-[13px] text-slate-600 mt-0.5">
              So sánh Precision@5, tỷ lệ tuân thủ tiên quyết và tỷ lệ gợi ý nhầm bài đã giải qua 3 hồ sơ học viên chuẩn.
            </p>
          </div>
          <div className="grid sm:grid-cols-3 gap-4 tabular-nums">
            <div className="p-4 rounded-lg bg-slate-50 border border-slate-200">
              <div className="text-[12px] text-slate-500">Precision@5 (Đề xuất phù hợp)</div>
              <div className="text-[20px] font-bold text-[#1D4ED8] mt-1">
                {recEval.summary.adaptive_precision_at_5}%{' '}
                <span className="text-[13px] font-normal text-slate-500">
                  vs {recEval.summary.random_precision_at_5}% (Ngẫu nhiên)
                </span>
              </div>
            </div>
            <div className="p-4 rounded-lg bg-slate-50 border border-slate-200">
              <div className="text-[12px] text-slate-500">Tuân thủ điều kiện tiên quyết</div>
              <div className="text-[20px] font-bold text-emerald-700 mt-1">
                {recEval.summary.adaptive_prereq_compliance}%{' '}
                <span className="text-[13px] font-normal text-slate-500">
                  vs {recEval.summary.random_prereq_compliance}% (Ngẫu nhiên)
                </span>
              </div>
            </div>
            <div className="p-4 rounded-lg bg-slate-50 border border-slate-200">
              <div className="text-[12px] text-slate-500">Gợi ý lặp lại bài đã giải</div>
              <div className="text-[20px] font-bold text-slate-950 mt-1">
                {recEval.summary.adaptive_solved_leak_rate}%{' '}
                <span className="text-[13px] font-normal text-slate-500">
                  vs {recEval.summary.random_solved_leak_rate}% (Ngẫu nhiên)
                </span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
