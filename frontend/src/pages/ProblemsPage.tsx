import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { CheckCircle2, Search } from 'lucide-react';
import { apiFetch, DOMAIN_LABELS, LEVEL_LABELS } from '../api';
import { ProblemSummary } from '../types';

const TRACK_TABS = [
  { id: 'all', label: 'Tất cả' },
  { id: 'paper', label: 'Paper Tracks' },
  { id: 'math_opt', label: 'Toán & Tối ưu' },
  { id: 'prep', label: 'Tiền xử lý & Chuỗi thời gian' },
  { id: 'classic', label: 'Học máy cổ điển' },
  { id: 'nlp_cv', label: 'NLP, CV & Gợi ý' },
  { id: 'eval', label: 'Đánh giá & MLOps' },
];

export function ProblemsPage() {
  const [problems, setProblems] = useState<ProblemSummary[]>([]);
  const [search, setSearch] = useState('');
  const [difficulty, setDifficulty] = useState('all');
  const [domain, setDomain] = useState('all');
  const [track, setTrack] = useState('all');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch<ProblemSummary[]>('/problems')
      .then(setProblems)
      .finally(() => setLoading(false));
  }, []);

  const filtered = problems.filter((p) => {
    if (difficulty !== 'all' && p.difficulty !== difficulty) return false;
    if (domain !== 'all' && p.skill_domain !== domain) return false;
    if (track === 'paper' && !p.category.startsWith('Paper:')) return false;
    if (track === 'math_opt' && !['linear_algebra', 'optimization'].includes(p.skill_domain)) return false;
    if (track === 'prep' && p.skill_domain !== 'preprocessing') return false;
    if (track === 'classic' && !['supervised_ml', 'unsupervised_ml'].includes(p.skill_domain)) return false;
    if (track === 'nlp_cv' && p.skill_domain !== 'nlp_cv') return false;
    if (track === 'eval' && p.skill_domain !== 'evaluation') return false;
    if (search.trim()) {
      const s = search.trim().toLowerCase();
      return (
        p.title.toLowerCase().includes(s) ||
        p.category.toLowerCase().includes(s) ||
        (p.dataset_name || '').toLowerCase().includes(s)
      );
    }
    return true;
  });

  const solvedCount = problems.filter((p) => p.solved).length;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 pb-5 border-b border-slate-200">
        <div>
          <h1 className="text-[24px] sm:text-[28px] font-bold tracking-[-0.02em] text-slate-950">
            Ngân hàng bài tập lập trình Học máy
          </h1>
          <p className="text-[14px] text-slate-600 mt-1">
            Cài đặt thuật toán từ đầu bằng NumPy và Scikit-learn với hệ thống chấm điểm tự động.
          </p>
        </div>
        <div className="text-[14px] text-slate-600 tabular-nums">
          Đã hoàn thành: <strong className="text-slate-950">{solvedCount}/{problems.length}</strong> bài
        </div>
      </div>

      {/* Connected Segmented Track Tabs */}
      <div className="overflow-x-auto pb-1">
        <div className="inline-flex bg-slate-100 p-1 rounded-lg border border-slate-200 whitespace-nowrap">
          {TRACK_TABS.map((tp) => (
            <button
              key={tp.id}
              type="button"
              onClick={() => setTrack(tp.id)}
              className={`px-3 py-1.5 rounded-md text-[13px] font-medium transition-colors ease-lab ${
                track === tp.id
                  ? 'bg-white text-slate-950 font-semibold shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {tp.label}
            </button>
          ))}
        </div>
      </div>

      {/* Search & Select Filters */}
      <div className="bg-white border border-slate-200 rounded-xl p-3.5 flex flex-wrap items-center gap-3">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Tìm theo tên bài, thuật toán hoặc dataset..."
            className="w-full pl-9 pr-3 py-2 rounded-lg bg-slate-50 border border-slate-200 text-[13px] text-slate-900 focus:outline-none focus:border-[#1D4ED8] focus:bg-white"
          />
        </div>

        <select
          value={difficulty}
          onChange={(e) => setDifficulty(e.target.value)}
          className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-200 text-[13px] text-slate-800 focus:outline-none focus:border-[#1D4ED8]"
        >
          <option value="all">Mọi độ khó</option>
          <option value="beginner">Cơ bản</option>
          <option value="intermediate">Trung cấp</option>
          <option value="advanced">Nâng cao</option>
        </select>

        <select
          value={domain}
          onChange={(e) => setDomain(e.target.value)}
          className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-200 text-[13px] text-slate-800 focus:outline-none focus:border-[#1D4ED8]"
        >
          <option value="all">Mọi chủ đề kỹ năng</option>
          {Object.entries(DOMAIN_LABELS).map(([k, label]) => (
            <option key={k} value={k}>
              {label}
            </option>
          ))}
        </select>
      </div>

      {/* Table */}
      <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-[14px] tabular-nums">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 text-[13px] font-semibold text-slate-600">
                <th className="py-3 px-4 w-12">TT</th>
                <th className="py-3 px-4">Bài tập</th>
                <th className="py-3 px-4">Chủ đề</th>
                <th className="py-3 px-4">Độ khó</th>
                <th className="py-3 px-4">Dữ liệu</th>
                <th className="py-3 px-4">Điểm cao nhất</th>
                <th className="py-3 px-4 text-right">Thưởng</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {loading ? (
                <tr>
                  <td colSpan={7} className="py-8 text-center text-[13px] text-slate-500">
                    Đang tải ngân hàng bài tập...
                  </td>
                </tr>
              ) : filtered.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-8 text-center text-[13px] text-slate-500">
                    Không có bài tập phù hợp bộ lọc.
                  </td>
                </tr>
              ) : (
                filtered.map((p, idx) => (
                  <tr key={p.id} className="hover:bg-slate-50/90 transition-colors ease-lab">
                    <td className="py-3.5 px-4">
                      {p.solved ? (
                        <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                      ) : (
                        <span className="text-[13px] text-slate-400">{idx + 1}</span>
                      )}
                    </td>
                    <td className="py-3.5 px-4">
                      <Link
                        to={`/problems/${p.slug}`}
                        className="font-semibold text-slate-950 hover:text-[#1D4ED8] transition-colors ease-lab block"
                      >
                        {p.title}
                      </Link>
                      <div className="text-[12px] text-slate-500 mt-0.5">
                        <span className={p.category.startsWith('Paper:') ? 'text-[#1D4ED8] font-medium' : ''}>
                          {p.category}
                        </span>
                      </div>
                    </td>
                    <td className="py-3.5 px-4 text-[13px] text-slate-600">
                      {DOMAIN_LABELS[p.skill_domain] || p.skill_domain}
                    </td>
                    <td className="py-3.5 px-4">
                      <span
                        className={`inline-block text-[12px] font-medium px-2.5 py-0.5 rounded ${
                          p.difficulty === 'beginner'
                            ? 'bg-emerald-50 text-emerald-700'
                            : p.difficulty === 'intermediate'
                              ? 'bg-amber-50 text-amber-800'
                              : 'bg-rose-50 text-rose-700'
                        }`}
                      >
                        {LEVEL_LABELS[p.difficulty] || p.difficulty}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 text-[13px] text-slate-600 font-mono">
                      {p.dataset_slug ? p.dataset_slug : <span className="font-sans text-slate-400">NumPy thuần</span>}
                    </td>
                    <td className="py-3.5 px-4 text-[13px] font-semibold">
                      {p.best_score !== null ? (
                        <span className={p.best_score >= 100 ? 'text-emerald-700' : 'text-amber-700'}>
                          {p.best_score}/100
                        </span>
                      ) : (
                        <span className="text-slate-400 font-normal">Chưa nộp</span>
                      )}
                    </td>
                    <td className="py-3.5 px-4 text-right text-[13px] font-semibold text-slate-700">
                      +{p.xp_reward} XP
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
