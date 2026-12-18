import { useEffect, useState } from 'react';
import { Link, Navigate } from 'react-router-dom';
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { ArrowRight, Brain, Code2 } from 'lucide-react';
import { apiFetch, LEVEL_LABELS } from '../api';
import { useAuth } from '../AuthContext';
import { SkillRadarChart } from '../components/SkillRadarChart';
import { DashboardData } from '../types';

interface LeaderboardEntry {
  rank: number;
  user_id: number;
  full_name: string;
  xp: number;
  streak_days: number;
  solved_problems: number;
  avg_score: number;
}

export function DashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState<DashboardData | null>(null);
  const [leaderboard, setLeaderboard] = useState<LeaderboardEntry[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user) {
      setLoading(false);
      return;
    }
    apiFetch<DashboardData>('/analytics/dashboard')
      .then(setData)
      .finally(() => setLoading(false));
    apiFetch<LeaderboardEntry[]>('/analytics/leaderboard')
      .then(setLeaderboard)
      .catch(() => {});
  }, [user]);

  if (!user) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-16 text-center space-y-4">
        <Brain className="w-10 h-10 text-[#1D4ED8] mx-auto" />
        <h1 className="text-[24px] font-bold text-slate-950">
          Theo dõi tiến độ và đề xuất lộ trình học tập
        </h1>
        <p className="text-[15px] text-slate-600">
          Đăng nhập để xem biểu đồ năng lực tám mảng Học máy, lịch sử chấm bài và gợi ý thích ứng theo kết quả của bạn.
        </p>
        <Link
          to="/auth"
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white font-semibold text-[14px] transition-colors ease-lab"
        >
          Đăng nhập trải nghiệm Demo
        </Link>
      </div>
    );
  }

  if (user.role === 'student' && user.onboarding_completed === false) {
    return <Navigate to="/onboarding" replace />;
  }

  if (loading || !data) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-12 text-slate-500 text-[14px]">
        Đang phân tích dữ liệu học tập...
      </div>
    );
  }

  const { kpis, skill_mastery, recommendations, score_trend, course_progress, recent_submissions } =
    data;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-5 border-b border-slate-200">
        <div>
          <h1 className="text-[24px] sm:text-[28px] font-bold tracking-[-0.02em] text-slate-950">
            Tiến độ của {data.user.full_name}
          </h1>
          <p className="text-[14px] text-slate-600 mt-1 tabular-nums">
            Trình độ tổng hợp: <strong className="text-slate-900">{kpis.overall_level}</strong> ·{' '}
            {kpis.total_submissions} lượt nộp bài · {kpis.quiz_attempts} bài trắc nghiệm
          </p>
        </div>
        <Link
          to="/problems"
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white font-semibold text-[14px] transition-colors ease-lab self-start"
        >
          <Code2 className="w-4 h-4" /> Tiếp tục luyện tập
        </Link>
      </div>

      {/* Unified 1px-divided KPI strip */}
      <div className="bg-white border border-slate-200 rounded-xl grid grid-cols-2 lg:grid-cols-4 divide-y lg:divide-y-0 lg:divide-x divide-slate-200 tabular-nums">
        <div className="p-5">
          <div className="text-[13px] text-slate-500">Bài tập đã vượt qua</div>
          <div className="text-[26px] font-bold text-slate-950 mt-1">
            {kpis.solved_problems}
            <span className="text-[15px] font-normal text-slate-400"> / {kpis.total_problems}</span>
          </div>
        </div>
        <div className="p-5">
          <div className="text-[13px] text-slate-500">Bài giảng hoàn thành</div>
          <div className="text-[26px] font-bold text-slate-950 mt-1">
            {kpis.completed_lessons}
            <span className="text-[15px] font-normal text-slate-400"> / {kpis.total_lessons}</span>
          </div>
        </div>
        <div className="p-5">
          <div className="text-[13px] text-slate-500">Điểm trung bình bài nộp</div>
          <div className="text-[26px] font-bold text-[#1D4ED8] mt-1">{kpis.avg_score}/100</div>
        </div>
        <div className="p-5">
          <div className="text-[13px] text-slate-500">Kinh nghiệm &amp; chuỗi ngày</div>
          <div className="text-[26px] font-bold text-slate-950 mt-1">
            {kpis.xp} XP{' '}
            <span className="text-[14px] font-medium text-slate-500">· {kpis.streak_days} ngày</span>
          </div>
        </div>
      </div>

      {/* Placement Assessment Recommended Courses */}
      {data.placement_assessment && data.placement_assessment.recommended_courses.length > 0 && (
        <section className="bg-white border border-slate-200 rounded-xl p-5 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-[16px] font-bold text-slate-950">
                Khóa học cần thiết từ đánh giá trình độ đầu vào ({LEVEL_LABELS[data.placement_assessment.determined_level] || data.placement_assessment.determined_level})
              </h2>
              <p className="text-[13px] text-slate-500">
                Mức độ sẵn sàng đầu vào: {data.placement_assessment.score_pct}%
              </p>
            </div>
            <Link to="/onboarding" className="text-[13px] font-semibold text-[#1D4ED8] hover:underline">
              Cập nhật khảo sát đầu vào
            </Link>
          </div>
          <div className="grid sm:grid-cols-3 gap-3">
            {data.placement_assessment.recommended_courses.map((rc) => (
              <Link
                key={rc.id}
                to={`/courses/${rc.slug}`}
                className="p-3.5 rounded-lg border border-slate-200 hover:border-[#1D4ED8]/50 bg-slate-50/70 transition-colors ease-lab"
              >
                <div className="text-[12px] text-slate-500">
                  {LEVEL_LABELS[rc.level] || rc.level} {rc.enrolled ? '· Đã ghi danh' : ''}
                </div>
                <div className="font-semibold text-[14px] text-slate-950 mt-0.5">{rc.title}</div>
              </Link>
            ))}
          </div>
        </section>
      )}

      {/* Adaptive Recommendations */}
      <section className="space-y-3">
        <div>
          <h2 className="text-[18px] font-bold text-slate-950">
            Đề xuất nội dung học phù hợp năng lực
          </h2>
          <p className="text-[14px] text-slate-600 mt-0.5">
            Phân tích tự động từ điểm bài tập, trắc nghiệm và mức độ hoàn thành bài giảng.
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl divide-y divide-slate-200">
          {recommendations.map((rec, idx) => (
            <div
              key={idx}
              className="p-5 flex flex-col md:flex-row md:items-center justify-between gap-4"
            >
              <div className="space-y-1 max-w-3xl">
                <div className="text-[13px] font-medium text-slate-500">
                  <span
                    className={
                      rec.type === 'remediation_problem'
                        ? 'text-rose-700 font-semibold'
                        : rec.type === 'theory_lesson'
                          ? 'text-amber-700 font-semibold'
                          : 'text-[#1D4ED8] font-semibold'
                    }
                  >
                    {rec.badge}
                  </span>
                  {' · '}
                  {rec.domain_label}
                  {' · '}
                  {LEVEL_LABELS[rec.difficulty] || rec.difficulty}
                </div>
                <h3 className="text-[16px] font-bold text-slate-950">{rec.title}</h3>
                <p className="text-[14px] text-slate-600 leading-relaxed">{rec.reason}</p>
              </div>
              <Link
                to={rec.action_url}
                className="inline-flex items-center gap-1.5 text-[14px] font-semibold text-[#1D4ED8] hover:text-[#1E40AF] shrink-0 transition-colors ease-lab"
              >
                {rec.action_label} <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
          ))}
        </div>
      </section>

      {/* Charts: Skill Radar + Score Trend */}
      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 bg-white border border-slate-200 rounded-xl p-5">
          <h2 className="text-[16px] font-bold text-slate-950">Biểu đồ năng lực 8 mảng Học máy</h2>
          <p className="text-[13px] text-slate-500 mt-0.5 mb-2">
            Tổng hợp từ chấm code (70%), trắc nghiệm (20%) và bài giảng (10%).
          </p>
          <SkillRadarChart data={skill_mastery} />
        </div>

        <div className="lg:col-span-7 bg-white border border-slate-200 rounded-xl p-5 flex flex-col">
          <h2 className="text-[16px] font-bold text-slate-950">Xu hướng điểm chấm bài tự động</h2>
          <p className="text-[13px] text-slate-500 mt-0.5 mb-4">12 lần nộp bài gần nhất</p>
          <div className="flex-1 min-h-[250px]">
            {score_trend.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={score_trend}>
                  <defs>
                    <linearGradient id="scoreGradLight" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#1D4ED8" stopOpacity={0.22} />
                      <stop offset="95%" stopColor="#1D4ED8" stopOpacity={0.0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="problem" stroke="#64748B" fontSize={11} />
                  <YAxis domain={[0, 100]} stroke="#64748B" fontSize={11} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#FFFFFF',
                      borderColor: '#CBD5E1',
                      borderRadius: '8px',
                      fontSize: '12px',
                      color: '#0F172A',
                    }}
                  />
                  <Area
                    type="monotone"
                    dataKey="score"
                    name="Điểm"
                    stroke="#1D4ED8"
                    strokeWidth={2}
                    fill="url(#scoreGradLight)"
                  />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-[13px] text-slate-500">
                Chưa có lịch sử nộp bài. Hãy thử giải bài tập đầu tiên.
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Course Progress & Recent Submissions */}
      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 bg-white border border-slate-200 rounded-xl p-5">
          <h2 className="text-[16px] font-bold text-slate-950 mb-4">Tiến độ khóa học</h2>
          <div className="divide-y divide-slate-100">
            {course_progress.map((cp) => (
              <Link
                key={cp.slug}
                to={`/courses/${cp.slug}`}
                className="block py-3.5 first:pt-0 last:pb-0 group"
              >
                <div className="flex items-center justify-between text-[13px] mb-1.5">
                  <span className="font-semibold text-slate-800 group-hover:text-[#1D4ED8] transition-colors ease-lab">
                    {cp.title}
                  </span>
                  <span className="text-[#1D4ED8] font-semibold tabular-nums">
                    {cp.progress_pct}%
                  </span>
                </div>
                <div className="w-full h-1.5 bg-slate-100 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-[#1D4ED8] rounded-full"
                    style={{ width: `${cp.progress_pct}%` }}
                  />
                </div>
                <div className="text-[12px] text-slate-500 mt-1 tabular-nums">
                  {cp.completed_lessons}/{cp.total_lessons} bài giảng hoàn thành
                </div>
              </Link>
            ))}
          </div>
        </div>

        <div className="lg:col-span-7 bg-white border border-slate-200 rounded-xl p-5">
          <h2 className="text-[16px] font-bold text-slate-950 mb-3">Lịch sử nộp bài gần đây</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-[13px] text-left tabular-nums">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500 font-medium">
                  <th className="py-2.5 pr-3">Bài tập</th>
                  <th className="py-2.5 px-2">Trạng thái</th>
                  <th className="py-2.5 px-2">Điểm</th>
                  <th className="py-2.5 px-2">Test</th>
                  <th className="py-2.5 pl-2 text-right">Thời gian</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {recent_submissions.map((s) => (
                  <tr key={s.id} className="hover:bg-slate-50 transition-colors ease-lab">
                    <td className="py-3 pr-3">
                      <Link
                        to={`/problems/${s.problem_slug}`}
                        className="font-semibold text-slate-900 hover:text-[#1D4ED8]"
                      >
                        {s.problem_title}
                      </Link>
                    </td>
                    <td className="py-3 px-2">
                      <span
                        className={`inline-block px-2 py-0.5 rounded text-[12px] font-medium ${
                          s.status === 'passed'
                            ? 'bg-emerald-50 text-emerald-700'
                            : 'bg-rose-50 text-rose-700'
                        }`}
                      >
                        {s.status === 'passed' ? 'Đạt' : 'Chưa đạt'}
                      </span>
                    </td>
                    <td className="py-3 px-2 font-semibold text-slate-900">{s.score}</td>
                    <td className="py-3 px-2 text-slate-600">
                      {s.passed_tests}/{s.total_tests}
                    </td>
                    <td className="py-3 pl-2 text-right text-slate-500">{s.runtime_ms} ms</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Leaderboard */}
      {leaderboard.length > 0 && (
        <div className="bg-white border border-slate-200 rounded-xl p-5">
          <h2 className="text-[16px] font-bold text-slate-950 mb-3">
            Bảng xếp hạng học viên (Leaderboard)
          </h2>
          <div className="overflow-x-auto">
            <table className="w-full text-[13px] text-left tabular-nums">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500 font-medium">
                  <th className="py-2.5 pr-3">Hạng</th>
                  <th className="py-2.5 px-2">Học viên</th>
                  <th className="py-2.5 px-2">Bài đã giải</th>
                  <th className="py-2.5 px-2">Điểm TB</th>
                  <th className="py-2.5 px-2">Chuỗi ngày</th>
                  <th className="py-2.5 pl-2 text-right">Tổng XP</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {leaderboard.map((row) => (
                  <tr
                    key={row.user_id}
                    className={row.user_id === data.user.id ? 'bg-blue-50/60' : 'hover:bg-slate-50'}
                  >
                    <td className="py-2.5 pr-3 font-bold text-slate-900">#{row.rank}</td>
                    <td className="py-2.5 px-2 font-semibold text-slate-900">{row.full_name}</td>
                    <td className="py-2.5 px-2 text-slate-700">{row.solved_problems}</td>
                    <td className="py-2.5 px-2 text-slate-700">{row.avg_score}</td>
                    <td className="py-2.5 px-2 text-slate-600">{row.streak_days} ngày</td>
                    <td className="py-2.5 pl-2 text-right font-bold text-[#1D4ED8]">{row.xp} XP</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
