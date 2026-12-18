import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiFetch, DOMAIN_LABELS, LEVEL_LABELS } from '../api';
import { CourseSummary } from '../types';

function formatDuration(mins: number): string {
  const h = Math.floor(mins / 60);
  const m = mins % 60;
  if (h === 0) return `${m} phút`;
  if (m === 0) return `${h} giờ`;
  return `${h} giờ ${m} phút`;
}

export function CoursesPage() {
  const [courses, setCourses] = useState<CourseSummary[]>([]);
  const [levelFilter, setLevelFilter] = useState('all');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch<CourseSummary[]>('/courses')
      .then(setCourses)
      .finally(() => setLoading(false));
  }, []);

  const filtered = courses.filter((c) => {
    if (levelFilter === 'enrolled') return Boolean(c.enrolled);
    return levelFilter === 'all' || c.level === levelFilter;
  });

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-5 border-b border-slate-200">
        <div>
          <h1 className="text-[24px] sm:text-[28px] font-bold tracking-[-0.02em] text-slate-950">
            Khóa học Học máy &amp; Khoa học Dữ liệu
          </h1>
          <p className="text-[14px] text-slate-600 mt-1">
            Bài giảng tích hợp công thức toán học LaTeX, ví dụ Python chạy ngay và bài kiểm tra trắc nghiệm.
          </p>
        </div>

        {/* Connected Segmented Toggle */}
        <div className="inline-flex bg-slate-100 p-1 rounded-lg border border-slate-200 self-start overflow-x-auto">
          {[
            { k: 'all', label: 'Tất cả' },
            { k: 'enrolled', label: 'Khóa học của tôi' },
            { k: 'beginner', label: 'Cơ bản' },
            { k: 'intermediate', label: 'Trung cấp' },
            { k: 'advanced', label: 'Nâng cao' },
          ].map((tab) => (
            <button
              key={tab.k}
              type="button"
              onClick={() => setLevelFilter(tab.k)}
              className={`px-3.5 py-1.5 rounded-md text-[13px] font-medium transition-colors ease-lab ${
                levelFilter === tab.k
                  ? 'bg-white text-slate-950 font-semibold shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="text-[14px] text-slate-500">Đang tải danh sách khóa học...</div>
      ) : (
        <div className="grid md:grid-cols-2 gap-5">
          {filtered.map((c) => (
            <Link
              key={c.id}
              to={`/courses/${c.slug}`}
              className="group bg-white border border-slate-200 hover:border-[#1D4ED8]/50 rounded-xl overflow-hidden flex flex-col transition-colors ease-lab"
            >
              <div className={`h-1.5 bg-gradient-to-r ${c.thumbnail_color}`} />
              <div className="p-6 flex-1 flex flex-col">
                <div className="text-[13px] font-medium text-slate-500 mb-2">
                  {LEVEL_LABELS[c.level] || c.level} · {DOMAIN_LABELS[c.skill_domain] || c.category}
                </div>

                <h2 className="text-[18px] font-bold text-slate-950 group-hover:text-[#1D4ED8] transition-colors ease-lab mb-2">
                  {c.title}
                </h2>
                <p className="text-[14px] text-slate-600 leading-relaxed flex-1">{c.description}</p>

                <div className="mt-5 space-y-2.5">
                  <div className="flex items-center justify-between text-[13px] text-slate-500 tabular-nums">
                    <span>Tiến độ hoàn thành</span>
                    <span className="font-semibold text-[#1D4ED8]">{c.progress_pct}%</span>
                  </div>
                  <div className="w-full h-1.5 bg-slate-100 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-[#1D4ED8] rounded-full"
                      style={{ width: `${c.progress_pct}%` }}
                    />
                  </div>

                  <div className="pt-2 flex items-center justify-between text-[13px] text-slate-500 tabular-nums">
                    <span>
                      {c.total_lessons} bài ({c.lesson_minutes ?? c.total_lessons * 20} phút) · {c.total_problems} bài tập
                      {c.enrolled ? ' · Đã ghi danh' : ''}
                    </span>
                    <span>
                      Tổng ~{formatDuration(c.total_minutes ?? c.estimated_hours * 60)}
                    </span>
                  </div>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
