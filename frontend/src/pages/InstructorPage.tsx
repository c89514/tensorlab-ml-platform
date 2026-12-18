import React, { useEffect, useState } from 'react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { BookOpen, Code2, FileText, GraduationCap, Pencil, Plus, Trash2, Upload, Users, Video, X } from 'lucide-react';
import { apiFetch, DOMAIN_LABELS } from '../api';
import { useAuth } from '../AuthContext';
import { CourseDetail, CourseSummary, ProblemSummary } from '../types';

interface InstructorAnalytics {
  summary: {
    total_students: number;
    total_courses: number;
    total_problems: number;
    total_submissions: number;
    overall_pass_rate: number;
  };
  problem_stats: {
    id: number;
    slug: string;
    title: string;
    difficulty: string;
    domain_label: string;
    submissions_count: number;
    pass_rate: number;
    avg_score: number;
  }[];
  recent_submissions: {
    id: number;
    student_name: string;
    student_email: string;
    problem_title: string;
    status: string;
    score: number;
    runtime_ms: number;
    created_at: string;
  }[];
  at_risk_students: {
    id: number;
    full_name: string;
    email: string;
    xp: number;
    solved_problems: number;
    submissions_count: number;
    avg_score: number;
  }[];
  recommender_eval?: {
    summary: {
      adaptive_precision_at_5: number;
      random_precision_at_5: number;
      adaptive_prereq_compliance: number;
      random_prereq_compliance: number;
      adaptive_solved_leak_rate: number;
      random_solved_leak_rate: number;
    };
  };
}

export function InstructorPage() {
  const { user } = useAuth();
  const [tab, setTab] = useState<'overview' | 'courses' | 'lessons' | 'problems'>('overview');
  const [analytics, setAnalytics] = useState<InstructorAnalytics | null>(null);
  const [courses, setCourses] = useState<CourseSummary[]>([]);
  const [problems, setProblems] = useState<ProblemSummary[]>([]);
  const [selectedCourseSlug, setSelectedCourseSlug] = useState('');
  const [selectedCourseDetail, setSelectedCourseDetail] = useState<CourseDetail | null>(null);
  const [msg, setMsg] = useState('');

  // Create Course state
  const [cTitle, setCTitle] = useState('');
  const [cSlug, setCSlug] = useState('');
  const [cDesc, setCDesc] = useState('');
  const [cLevel, setCLevel] = useState('beginner');
  const [cDomain, setCDomain] = useState('supervised_ml');

  // Create / Edit Lesson state
  const [editingLessonId, setEditingLessonId] = useState<number | null>(null);
  const [lTitle, setLTitle] = useState('');
  const [lSlug, setLSlug] = useState('');
  const [lDomain, setLDomain] = useState('linear_algebra');
  const [lVideoUrl, setLVideoUrl] = useState('');
  const [lVideoTitle, setLVideoTitle] = useState('');
  const [uploadingVideo, setUploadingVideo] = useState(false);
  const [lContent, setLContent] = useState('### Nội dung bài giảng\nViết công thức KaTeX hoặc hướng dẫn tại đây.');
  const [lCode, setLCode] = useState('import numpy as np\nprint("Hello TensorLab")');

  // Create Problem state
  const [pTitle, setPTitle] = useState('');
  const [pSlug, setPSlug] = useState('');
  const [pDiff, setPDiff] = useState('beginner');
  const [pDomain, setPDomain] = useState('linear_algebra');
  const [pDesc, setPDesc] = useState('');
  const [pStarter, setPStarter] = useState('import numpy as np\n\ndef solve(x):\n    pass\n');
  const [pTestCode, setPTestCode] = useState('assert solve(2) == 4');

  const isAuthorized = Boolean(user && (user.role === 'instructor' || user.role === 'admin'));

  const refreshAll = () => {
    if (!isAuthorized) return;
    apiFetch<InstructorAnalytics>('/analytics/instructor').then(setAnalytics).catch(() => {});
    apiFetch<CourseSummary[]>('/courses')
      .then((list) => {
        setCourses(list);
        if (list.length > 0 && !selectedCourseSlug) {
          setSelectedCourseSlug(list[0].slug);
        }
      })
      .catch(() => {});
    apiFetch<ProblemSummary[]>('/problems').then(setProblems).catch(() => {});
  };

  useEffect(() => {
    refreshAll();
  }, [user]);

  useEffect(() => {
    if (!selectedCourseSlug || !isAuthorized) return;
    apiFetch<CourseDetail>(`/courses/${selectedCourseSlug}`)
      .then(setSelectedCourseDetail)
      .catch(() => {});
  }, [selectedCourseSlug, user]);

  if (!isAuthorized) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-16 text-center space-y-3">
        <GraduationCap className="w-10 h-10 text-[#1D4ED8] mx-auto" />
        <h1 className="text-[22px] font-bold text-slate-950">Khu vực dành riêng cho Giảng viên</h1>
        <p className="text-[14px] text-slate-600">
          Vui lòng đăng nhập bằng tài khoản Giảng viên (`giangvien@tensorlab.vn`) hoặc Quản trị viên để quản lý khóa học, bài giảng, bài tập và thống kê lớp.
        </p>
      </div>
    );
  }

  const handleCreateCourse = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg('');
    await apiFetch('/courses', {
      method: 'POST',
      body: JSON.stringify({
        slug: cSlug,
        title: cTitle,
        description: cDesc,
        level: cLevel,
        category: DOMAIN_LABELS[cDomain] || 'Học máy',
        skill_domain: cDomain,
      }),
    });
    setCTitle('');
    setCSlug('');
    setCDesc('');
    setMsg('Đã tạo khóa học mới thành công.');
    refreshAll();
  };

  const handleDeleteCourse = async (id: number) => {
    await apiFetch(`/courses/${id}`, { method: 'DELETE' });
    refreshAll();
  };

  const resetLessonForm = () => {
    setEditingLessonId(null);
    setLTitle('');
    setLSlug('');
    setLVideoUrl('');
    setLVideoTitle('');
    setLContent('### Nội dung bài giảng\nViết công thức KaTeX hoặc hướng dẫn tại đây.');
    setLCode('import numpy as np\nprint("Hello TensorLab")');
  };

  const handleSaveLesson = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCourseDetail) return;
    setMsg('');
    if (editingLessonId) {
      await apiFetch(`/lessons/${editingLessonId}`, {
        method: 'PUT',
        body: JSON.stringify({
          title: lTitle,
          content_md: lContent,
          code_example: lCode,
          video_url: lVideoUrl,
          video_title: lVideoTitle,
          skill_domain: lDomain,
        }),
      });
      setMsg('Đã cập nhật bài giảng và video minh họa.');
    } else {
      await apiFetch(`/courses/${selectedCourseDetail.id}/lessons`, {
        method: 'POST',
        body: JSON.stringify({
          slug: lSlug,
          title: lTitle,
          content_md: lContent,
          code_example: lCode,
          video_url: lVideoUrl,
          video_title: lVideoTitle,
          skill_domain: lDomain,
          order_index: selectedCourseDetail.lessons.length + 1,
        }),
      });
      setMsg('Đã thêm bài giảng mới vào khóa học.');
    }
    resetLessonForm();
    apiFetch<CourseDetail>(`/courses/${selectedCourseSlug}`).then(setSelectedCourseDetail);
    refreshAll();
  };

  const handleUploadLessonVideo = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploadingVideo(true);
    setMsg('');
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await apiFetch<{ video_url: string; filename: string }>('/videos/upload', {
        method: 'POST',
        body: formData,
      });
      setLVideoUrl(res.video_url);
      if (!lVideoTitle) {
        setLVideoTitle(file.name.replace(/\.[^.]+$/, ''));
      }
      setMsg(`Đã tải lên video ${res.filename}.`);
    } catch (err) {
      setMsg(err instanceof Error ? err.message : 'Lỗi tải video.');
    } finally {
      setUploadingVideo(false);
      e.target.value = '';
    }
  };

  const handleDeleteLesson = async (lessonId: number) => {
    await apiFetch(`/lessons/${lessonId}`, { method: 'DELETE' });
    apiFetch<CourseDetail>(`/courses/${selectedCourseSlug}`).then(setSelectedCourseDetail);
    refreshAll();
  };

  const handleCreateProblem = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg('');
    await apiFetch('/problems', {
      method: 'POST',
      body: JSON.stringify({
        slug: pSlug,
        title: pTitle,
        difficulty: pDiff,
        category: DOMAIN_LABELS[pDomain] || 'Học máy',
        skill_domain: pDomain,
        description_md: pDesc,
        starter_code: pStarter,
        solution_code: pStarter,
        test_cases: [{ name: 'Kiểm thử cơ bản', code: pTestCode, is_hidden: false, weight: 100 }],
      }),
    });
    setPTitle('');
    setPSlug('');
    setPDesc('');
    setMsg('Đã thêm bài tập lập trình mới thành công.');
    refreshAll();
  };

  const handleDeleteProblem = async (id: number) => {
    await apiFetch(`/problems/${id}`, { method: 'DELETE' });
    refreshAll();
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4 pb-5 border-b border-slate-200">
        <div>
          <h1 className="text-[24px] sm:text-[28px] font-bold tracking-[-0.02em] text-slate-950">
            Studio quản lý Giảng viên
          </h1>
          <p className="text-[14px] text-slate-600 mt-1">
            Quản trị khóa học, bài giảng, ngân hàng bài tập lập trình và theo dõi kết quả lớp học.
          </p>
        </div>

        <div className="inline-flex bg-slate-100 p-1 rounded-lg border border-slate-200 overflow-x-auto">
          {[
            { id: 'overview', label: 'Thống kê lớp học', icon: Users },
            { id: 'courses', label: 'Khóa học', icon: BookOpen },
            { id: 'lessons', label: 'Bài giảng', icon: FileText },
            { id: 'problems', label: 'Bài tập', icon: Code2 },
          ].map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id as typeof tab)}
              className={`px-3 py-1.5 rounded-md text-[13px] font-medium flex items-center gap-1.5 transition-colors ease-lab whitespace-nowrap ${
                tab === t.id
                  ? 'bg-white text-slate-950 font-semibold shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <t.icon className="w-3.5 h-3.5" /> {t.label}
            </button>
          ))}
        </div>
      </div>

      {msg && (
        <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 text-[13px]">
          {msg}
        </div>
      )}

      {tab === 'overview' && analytics && (
        <div className="space-y-6">
          <div className="bg-white border border-slate-200 rounded-xl grid grid-cols-2 lg:grid-cols-5 divide-y lg:divide-y-0 lg:divide-x divide-slate-200 tabular-nums">
            {[
              { label: 'Học viên', val: analytics.summary.total_students },
              { label: 'Khóa học', val: analytics.summary.total_courses },
              { label: 'Bài tập ML', val: analytics.summary.total_problems },
              { label: 'Lượt nộp bài', val: analytics.summary.total_submissions },
              { label: 'Tỷ lệ đạt chung', val: `${analytics.summary.overall_pass_rate}%` },
            ].map((k) => (
              <div key={k.label} className="p-4">
                <div className="text-[13px] text-slate-500">{k.label}</div>
                <div className="text-[24px] font-bold text-slate-950 mt-1">{k.val}</div>
              </div>
            ))}
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-6">
            <h2 className="text-[16px] font-bold text-slate-950 mb-4">
              Điểm trung bình &amp; tỷ lệ đạt theo từng bài tập
            </h2>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={analytics.problem_stats}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="slug" stroke="#64748B" fontSize={10} />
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
                  <Bar dataKey="avg_score" name="Điểm TB" fill="#1D4ED8" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="pass_rate" name="Tỷ lệ đạt (%)" fill="#10B981" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* At-Risk Students */}
          <div className="bg-white border border-slate-200 rounded-xl p-6">
            <h2 className="text-[16px] font-bold text-slate-950 mb-1">
              Học viên cần hỗ trợ thêm ({analytics.at_risk_students.length})
            </h2>
            <p className="text-[13px] text-slate-500 mb-3">
              Học viên giải dưới 2 bài hoặc có điểm trung bình dưới 65/100.
            </p>
            {analytics.at_risk_students.length === 0 ? (
              <p className="text-[13px] text-emerald-700">Tất cả học viên đều đang giữ tiến độ tốt.</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-[13px] text-left tabular-nums">
                  <thead>
                    <tr className="border-b border-slate-200 text-slate-500 font-semibold">
                      <th className="py-2">Học viên</th>
                      <th className="py-2">Email</th>
                      <th className="py-2">Đã giải</th>
                      <th className="py-2">Số lần nộp</th>
                      <th className="py-2 text-right">Điểm TB</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {analytics.at_risk_students.map((st) => (
                      <tr key={st.id}>
                        <td className="py-2.5 font-semibold text-slate-950">{st.full_name}</td>
                        <td className="py-2.5 font-mono text-slate-600">{st.email}</td>
                        <td className="py-2.5 text-slate-700">{st.solved_problems}</td>
                        <td className="py-2.5 text-slate-700">{st.submissions_count}</td>
                        <td className="py-2.5 text-right font-semibold text-rose-700">{st.avg_score}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Recommender vs Random Baseline */}
          {analytics.recommender_eval && (
            <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-3">
              <h2 className="text-[16px] font-bold text-slate-950">
                Hiệu quả Hệ gợi ý Adaptive so với Baseline Ngẫu nhiên
              </h2>
              <div className="grid sm:grid-cols-3 gap-4 tabular-nums">
                <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200">
                  <div className="text-[12px] text-slate-500">Precision@5</div>
                  <div className="text-[18px] font-bold text-[#1D4ED8] mt-0.5">
                    {analytics.recommender_eval.summary.adaptive_precision_at_5}%{' '}
                    <span className="text-[12px] font-normal text-slate-500">
                      (Ngẫu nhiên: {analytics.recommender_eval.summary.random_precision_at_5}%)
                    </span>
                  </div>
                </div>
                <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200">
                  <div className="text-[12px] text-slate-500">Tuân thủ tiên quyết</div>
                  <div className="text-[18px] font-bold text-emerald-700 mt-0.5">
                    {analytics.recommender_eval.summary.adaptive_prereq_compliance}%{' '}
                    <span className="text-[12px] font-normal text-slate-500">
                      (Ngẫu nhiên: {analytics.recommender_eval.summary.random_prereq_compliance}%)
                    </span>
                  </div>
                </div>
                <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200">
                  <div className="text-[12px] text-slate-500">Gợi ý lặp bài đã giải</div>
                  <div className="text-[18px] font-bold text-slate-950 mt-0.5">
                    {analytics.recommender_eval.summary.adaptive_solved_leak_rate}%{' '}
                    <span className="text-[12px] font-normal text-slate-500">
                      (Ngẫu nhiên: {analytics.recommender_eval.summary.random_solved_leak_rate}%)
                    </span>
                  </div>
                </div>
              </div>
            </div>
          )}

          <div className="bg-white border border-slate-200 rounded-xl p-6">
            <h2 className="text-[16px] font-bold text-slate-950 mb-3">
              Bài nộp gần nhất của học viên
            </h2>
            <div className="overflow-x-auto">
              <table className="w-full text-[13px] text-left tabular-nums">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500 font-semibold">
                    <th className="py-2.5">Học viên</th>
                    <th className="py-2.5">Bài tập</th>
                    <th className="py-2.5">Trạng thái</th>
                    <th className="py-2.5">Điểm</th>
                    <th className="py-2.5 text-right">Thời gian</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {analytics.recent_submissions.map((s) => (
                    <tr key={s.id}>
                      <td className="py-2.5 text-slate-950 font-semibold">{s.student_name}</td>
                      <td className="py-2.5 text-slate-700">{s.problem_title}</td>
                      <td className="py-2.5">
                        <span
                          className={`px-2 py-0.5 rounded text-[12px] font-medium ${
                            s.status === 'passed'
                              ? 'bg-emerald-50 text-emerald-700'
                              : 'bg-rose-50 text-rose-700'
                          }`}
                        >
                          {s.status}
                        </span>
                      </td>
                      <td className="py-2.5 font-semibold text-[#1D4ED8]">{s.score}</td>
                      <td className="py-2.5 text-right text-slate-500">{s.runtime_ms} ms</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {tab === 'courses' && (
        <div className="grid lg:grid-cols-12 gap-6 items-start">
          <form
            onSubmit={handleCreateCourse}
            className="lg:col-span-5 bg-white border border-slate-200 rounded-xl p-5 space-y-3"
          >
            <h2 className="text-[16px] font-bold text-slate-950 flex items-center gap-1.5">
              <Plus className="w-4 h-4 text-[#1D4ED8]" /> Tạo khóa học mới
            </h2>
            <input
              required
              placeholder="Tên khóa học"
              value={cTitle}
              onChange={(e) => setCTitle(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
            />
            <input
              required
              placeholder="Slug (vd: tree-ensemble-ml)"
              value={cSlug}
              onChange={(e) => setCSlug(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
            />
            <div className="grid grid-cols-2 gap-2">
              <select
                value={cLevel}
                onChange={(e) => setCLevel(e.target.value)}
                className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
              >
                <option value="beginner">Cơ bản</option>
                <option value="intermediate">Trung cấp</option>
                <option value="advanced">Nâng cao</option>
              </select>
              <select
                value={cDomain}
                onChange={(e) => setCDomain(e.target.value)}
                className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
              >
                {Object.entries(DOMAIN_LABELS).map(([k, v]) => (
                  <option key={k} value={k}>
                    {v}
                  </option>
                ))}
              </select>
            </div>
            <textarea
              required
              rows={3}
              placeholder="Mô tả khóa học..."
              value={cDesc}
              onChange={(e) => setCDesc(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
            />
            <button
              type="submit"
              className="w-full py-2.5 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white font-semibold text-[13px] transition-colors ease-lab"
            >
              Thêm khóa học
            </button>
          </form>

          <div className="lg:col-span-7 bg-white border border-slate-200 rounded-xl divide-y divide-slate-200">
            {courses.map((c) => (
              <div key={c.id} className="p-4 flex items-center justify-between gap-3">
                <div>
                  <div className="font-semibold text-[14px] text-slate-950">{c.title}</div>
                  <div className="text-[12px] text-slate-500 mt-0.5 tabular-nums">
                    {c.slug} · {c.total_lessons} bài giảng · {c.total_problems} bài tập
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => handleDeleteCourse(c.id)}
                  className="p-2 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-slate-100 transition-colors ease-lab"
                  title="Xóa khóa học"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'lessons' && (
        <div className="grid lg:grid-cols-12 gap-6 items-start">
          <form
            onSubmit={handleSaveLesson}
            className="lg:col-span-5 bg-white border border-slate-200 rounded-xl p-5 space-y-3"
          >
            <div className="flex items-center justify-between gap-2">
              <h2 className="text-[16px] font-bold text-slate-950 flex items-center gap-1.5">
                {editingLessonId ? <Pencil className="w-4 h-4 text-[#1D4ED8]" /> : <Plus className="w-4 h-4 text-[#1D4ED8]" />}
                {editingLessonId ? 'Chỉnh sửa bài giảng & video' : 'Thêm bài giảng vào khóa học'}
              </h2>
              {editingLessonId && (
                <button
                  type="button"
                  onClick={resetLessonForm}
                  className="inline-flex items-center gap-1 text-[12px] font-medium text-slate-500 hover:text-slate-900"
                >
                  <X className="w-3.5 h-3.5" /> Hủy sửa
                </button>
              )}
            </div>
            <select
              disabled={Boolean(editingLessonId)}
              value={selectedCourseSlug}
              onChange={(e) => setSelectedCourseSlug(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900 disabled:opacity-60"
            >
              {courses.map((c) => (
                <option key={c.id} value={c.slug}>
                  {c.title}
                </option>
              ))}
            </select>
            <input
              required
              placeholder="Tiêu đề bài giảng"
              value={lTitle}
              onChange={(e) => setLTitle(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
            />
            <input
              required={!editingLessonId}
              disabled={Boolean(editingLessonId)}
              placeholder="Slug (vd: bai-giang-gradient)"
              value={lSlug}
              onChange={(e) => setLSlug(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900 disabled:opacity-60"
            />
            <div className="space-y-2 p-3 rounded-lg bg-slate-50 border border-slate-200">
              <div className="flex items-center justify-between gap-2">
                <span className="text-[12px] font-semibold text-slate-700 flex items-center gap-1">
                  <Video className="w-3.5 h-3.5 text-[#1D4ED8]" /> Video bài giảng (tùy chọn)
                </span>
                <label className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-white border border-slate-300 hover:bg-slate-100 text-[12px] font-semibold text-slate-800 cursor-pointer transition-colors ease-lab">
                  <Upload className="w-3.5 h-3.5 text-[#1D4ED8]" />
                  {uploadingVideo ? 'Đang tải...' : 'Tải MP4/WebM'}
                  <input
                    type="file"
                    accept="video/mp4,video/webm,.mp4,.webm"
                    onChange={handleUploadLessonVideo}
                    disabled={uploadingVideo}
                    className="hidden"
                  />
                </label>
              </div>
              <input
                placeholder="Link YouTube (https://youtube.com/watch?v=...) hoặc /api/videos/..."
                value={lVideoUrl}
                onChange={(e) => setLVideoUrl(e.target.value)}
                className="w-full px-3 py-1.5 rounded-md bg-white border border-slate-300 text-[12px] text-slate-900"
              />
              <input
                placeholder="Tiêu đề hiển thị cho video"
                value={lVideoTitle}
                onChange={(e) => setLVideoTitle(e.target.value)}
                className="w-full px-3 py-1.5 rounded-md bg-white border border-slate-300 text-[12px] text-slate-900"
              />
            </div>
            <select
              value={lDomain}
              onChange={(e) => setLDomain(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
            >
              {Object.entries(DOMAIN_LABELS).map(([k, v]) => (
                <option key={k} value={k}>
                  {v}
                </option>
              ))}
            </select>
            <textarea
              required
              rows={5}
              value={lContent}
              onChange={(e) => setLContent(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
            />
            <textarea
              rows={3}
              value={lCode}
              onChange={(e) => setLCode(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-[#0E1117] border border-slate-800 text-[13px] font-mono text-slate-100"
            />
            <button
              type="submit"
              className="w-full py-2.5 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white font-semibold text-[13px] transition-colors ease-lab"
            >
              {editingLessonId ? 'Lưu cập nhật bài giảng' : 'Thêm bài giảng'}
            </button>
          </form>

          <div className="lg:col-span-7 bg-white border border-slate-200 rounded-xl divide-y divide-slate-200">
            {selectedCourseDetail?.lessons.map((les) => (
              <div key={les.id} className="p-4 flex items-center justify-between gap-3">
                <div className="min-w-0">
                  <div className="font-semibold text-[14px] text-slate-950 flex items-center gap-2">
                    <span className="truncate">{les.title}</span>
                    {les.video_url && (
                      <span className="inline-flex items-center gap-1 text-[11px] font-medium px-2 py-0.5 rounded bg-blue-50 text-[#1D4ED8] border border-blue-200 shrink-0">
                        <Video className="w-3 h-3" /> Video
                      </span>
                    )}
                  </div>
                  <div className="text-[12px] text-slate-500 mt-0.5 tabular-nums truncate">
                    {les.slug} · {les.duration_minutes} phút
                  </div>
                </div>
                <div className="flex items-center gap-1 shrink-0">
                  <button
                    type="button"
                    onClick={() => {
                      setEditingLessonId(les.id);
                      setLTitle(les.title);
                      setLSlug(les.slug);
                      setLDomain(les.skill_domain);
                      setLVideoUrl(les.video_url || '');
                      setLVideoTitle(les.video_title || '');
                      setLContent(les.content_md);
                      setLCode(les.code_example || '');
                      setMsg('');
                    }}
                    className="p-2 rounded-lg text-slate-400 hover:text-[#1D4ED8] hover:bg-slate-100 transition-colors ease-lab"
                    title="Chỉnh sửa bài giảng"
                  >
                    <Pencil className="w-4 h-4" />
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDeleteLesson(les.id)}
                    className="p-2 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-slate-100 transition-colors ease-lab"
                    title="Xóa bài giảng"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'problems' && (
        <div className="grid lg:grid-cols-12 gap-6 items-start">
          <form
            onSubmit={handleCreateProblem}
            className="lg:col-span-5 bg-white border border-slate-200 rounded-xl p-5 space-y-3"
          >
            <h2 className="text-[16px] font-bold text-slate-950 flex items-center gap-1.5">
              <Plus className="w-4 h-4 text-[#1D4ED8]" /> Tạo bài tập lập trình mới
            </h2>
            <input
              required
              placeholder="Tên bài tập"
              value={pTitle}
              onChange={(e) => setPTitle(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
            />
            <input
              required
              placeholder="Slug (vd: cosine-similarity)"
              value={pSlug}
              onChange={(e) => setPSlug(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
            />
            <div className="grid grid-cols-2 gap-2">
              <select
                value={pDiff}
                onChange={(e) => setPDiff(e.target.value)}
                className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
              >
                <option value="beginner">Cơ bản</option>
                <option value="intermediate">Trung cấp</option>
                <option value="advanced">Nâng cao</option>
              </select>
              <select
                value={pDomain}
                onChange={(e) => setPDomain(e.target.value)}
                className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
              >
                {Object.entries(DOMAIN_LABELS).map(([k, v]) => (
                  <option key={k} value={k}>
                    {v}
                  </option>
                ))}
              </select>
            </div>
            <textarea
              required
              rows={3}
              placeholder="Đề bài (hỗ trợ Markdown & LaTeX)..."
              value={pDesc}
              onChange={(e) => setPDesc(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
            />
            <textarea
              required
              rows={3}
              placeholder="Starter code"
              value={pStarter}
              onChange={(e) => setPStarter(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-[#0E1117] border border-slate-800 text-[13px] font-mono text-slate-100"
            />
            <input
              required
              placeholder="Assertion test case (vd: assert solve(2) == 4)"
              value={pTestCode}
              onChange={(e) => setPTestCode(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] font-mono text-slate-900"
            />
            <button
              type="submit"
              className="w-full py-2.5 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white font-semibold text-[13px] transition-colors ease-lab"
            >
              Thêm bài tập
            </button>
          </form>

          <div className="lg:col-span-7 bg-white border border-slate-200 rounded-xl divide-y divide-slate-200">
            {problems.map((p) => (
              <div key={p.id} className="p-4 flex items-center justify-between gap-3">
                <div>
                  <div className="font-semibold text-[14px] text-slate-950">{p.title}</div>
                  <div className="text-[12px] text-slate-500 mt-0.5 tabular-nums">
                    {p.slug} · {DOMAIN_LABELS[p.skill_domain] || p.skill_domain} · +{p.xp_reward} XP
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => handleDeleteProblem(p.id)}
                  className="p-2 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-slate-100 transition-colors ease-lab"
                  title="Xóa bài tập"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
