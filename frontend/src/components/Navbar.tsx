import { useEffect, useState } from 'react';
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom';
import { LogOut } from 'lucide-react';
import { useAuth } from '../AuthContext';

const ROLE_LABELS: Record<string, string> = {
  admin: 'Quản trị viên',
  instructor: 'Giảng viên',
  student: 'Học viên',
};

export function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const isHome = location.pathname === '/';
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 12);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  const headerSurface =
    isHome && !scrolled
      ? 'bg-transparent border-b border-transparent'
      : 'bg-white/95 backdrop-blur-md border-b border-slate-200';

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `relative py-5 text-[14px] font-medium transition-colors ease-lab whitespace-nowrap ${
      isActive
        ? 'text-[#1D4ED8] font-semibold after:absolute after:bottom-0 after:left-0 after:right-0 after:h-[2px] after:bg-[#1D4ED8]'
        : 'text-slate-600 hover:text-slate-950'
    }`;

  return (
    <header className={`sticky top-0 z-40 transition-colors ease-lab ${headerSurface}`}>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-6">
        <Link to="/" className="flex items-center gap-2 shrink-0 group">
          <span className="w-2.5 h-2.5 rounded-sm bg-[#1D4ED8] transition-transform ease-lab group-hover:scale-110" />
          <span className="text-[21px] font-extrabold tracking-[-0.03em] text-slate-950">
            TensorLab
          </span>
        </Link>

        <nav className="hidden md:flex items-center gap-5">
          <NavLink to="/dashboard" className={navLinkClass}>
            Tiến độ
          </NavLink>
          <NavLink to="/courses" className={navLinkClass}>
            Khóa học
          </NavLink>
          <NavLink to="/problems" className={navLinkClass}>
            Bài tập ML
          </NavLink>
          <NavLink to="/playground" className={navLinkClass}>
            Playground
          </NavLink>
          <NavLink to="/datasets" className={navLinkClass}>
            Dữ liệu
          </NavLink>
          {(user?.role === 'instructor' || user?.role === 'admin') && (
            <NavLink to="/instructor" className={navLinkClass}>
              Giảng viên
            </NavLink>
          )}
          {user?.role === 'admin' && (
            <NavLink to="/admin" className={navLinkClass}>
              Quản trị
            </NavLink>
          )}
        </nav>

        <div className="flex items-center gap-4 shrink-0">
          {user ? (
            <>
              <div className="hidden sm:flex items-center gap-3 text-[13px] text-slate-600 tabular-nums">
                <span>
                  <strong className="font-semibold text-slate-900">{user.xp}</strong> XP
                </span>
                <span className="text-slate-300">|</span>
                <span>
                  <strong className="font-semibold text-slate-900">{user.streak_days}</strong> ngày
                </span>
              </div>
              <Link to="/profile" className="hidden lg:block text-right hover:opacity-80 transition-opacity ease-lab">
                <div className="text-[13px] font-semibold text-slate-900 leading-tight">
                  {user.full_name}
                </div>
                <div className="text-[12px] text-[#1D4ED8] font-medium">
                  {ROLE_LABELS[user.role] || 'Học viên'} · Hồ sơ
                </div>
              </Link>
              <button
                type="button"
                onClick={() => {
                  logout();
                  navigate('/auth');
                }}
                className="p-2 rounded-lg text-slate-500 hover:text-rose-600 hover:bg-slate-100 transition-colors ease-lab"
                title="Đăng xuất"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </>
          ) : (
            <Link
              to="/auth"
              className="px-4 py-2 rounded-lg text-[14px] font-semibold bg-[#1D4ED8] hover:bg-[#1E40AF] text-white transition-colors ease-lab"
            >
              Đăng nhập
            </Link>
          )}
        </div>
      </div>

      {/* Mobile Nav */}
      <div className="md:hidden flex items-center gap-4 overflow-x-auto px-4 py-2 border-t border-slate-200/80 bg-white/95 text-[13px]">
        <NavLink to="/dashboard" className="text-slate-700 hover:text-[#1D4ED8] whitespace-nowrap font-medium">
          Tiến độ
        </NavLink>
        <NavLink to="/courses" className="text-slate-700 hover:text-[#1D4ED8] whitespace-nowrap font-medium">
          Khóa học
        </NavLink>
        <NavLink to="/problems" className="text-slate-700 hover:text-[#1D4ED8] whitespace-nowrap font-medium">
          Bài tập ML
        </NavLink>
        <NavLink to="/playground" className="text-slate-700 hover:text-[#1D4ED8] whitespace-nowrap font-medium">
          Playground
        </NavLink>
        <NavLink to="/datasets" className="text-slate-700 hover:text-[#1D4ED8] whitespace-nowrap font-medium">
          Dữ liệu
        </NavLink>
        {(user?.role === 'instructor' || user?.role === 'admin') && (
          <NavLink to="/instructor" className="text-slate-700 hover:text-[#1D4ED8] whitespace-nowrap font-medium">
            Giảng viên
          </NavLink>
        )}
        {user?.role === 'admin' && (
          <NavLink to="/admin" className="text-slate-700 hover:text-[#1D4ED8] whitespace-nowrap font-medium">
            Quản trị
          </NavLink>
        )}
        {user && (
          <NavLink to="/profile" className="text-[#1D4ED8] whitespace-nowrap font-medium">
            Hồ sơ
          </NavLink>
        )}
      </div>
    </header>
  );
}
