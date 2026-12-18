import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, BookOpen, CheckCircle2, Compass, RotateCcw } from 'lucide-react';
import { apiFetch } from '../api';
import { useAuth } from '../AuthContext';
import { User } from '../types';

interface AssessmentPayload {
  assessment_mode?: string;
  background_options: { id: string; label: string }[];
  goal_options: { id: string; label: string }[];
  questions: {
    id: string;
    domain: string;
    topic_label: string;
    question: string;
    helper_text: string;
    options: string[];
  }[];
  last_result: {
    score_pct: number;
    determined_level: string;
    level_label: string;
    background: string;
    learning_goal: string;
    recommended_courses: RecommendedCourse[];
  } | null;
}

interface RecommendedCourse {
  id: number;
  slug: string;
  title: string;
  level: string;
  level_label: string;
  estimated_hours: number;
  total_lessons: number;
  total_problems: number;
  enrolled: boolean;
  reason: string;
}

interface SubmitResult {
  score_pct: number;
  readiness_score: number;
  max_score: number;
  determined_level: string;
  level_label: string;
  summary: string;
  details: {
    id: string;
    topic_label: string;
    selected_index: number;
    selected_label: string;
    status: 'ready' | 'need_prework';
    advice: string;
    action_url: string;
  }[];
  prework_tips: {
    id: string;
    topic_label: string;
    rating: number;
    status: string;
    recommendation: string;
    action_url: string;
  }[];
  recommended_courses: RecommendedCourse[];
  user: User;
}

export function OnboardingPage() {
  const { user, refreshUser } = useAuth();
  const navigate = useNavigate();

  const [assessment, setAssessment] = useState<AssessmentPayload | null>(null);
  const [background, setBackground] = useState('python_basic');
  const [learningGoal, setLearningGoal] = useState('foundations');
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [autoEnroll, setAutoEnroll] = useState(true);
  const [result, setResult] = useState<SubmitResult | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!user) return;
    apiFetch<AssessmentPayload>('/onboarding/assessment')
      .then((data) => {
        setAssessment(data);
        if (data.last_result) {
          setBackground(data.last_result.background);
          setLearningGoal(data.last_result.learning_goal);
        }
      })
      .catch(() => {});
  }, [user]);

  if (!user) {
    return (
      <div className="max-w-xl mx-auto px-4 py-16 text-center space-y-3">
        <p className="text-[15px] text-slate-600">
          Vui lòng đăng nhập hoặc đăng ký tài khoản để thực hiện khảo sát trình độ đầu vào.
        </p>
        <Link to="/auth" className="inline-block px-4 py-2 rounded-lg bg-[#1D4ED8] text-white text-[14px] font-semibold">
          Đăng nhập / Đăng ký
        </Link>
      </div>
    );
  }

  if (!assessment) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-12 text-[14px] text-slate-500">
        Đang tải biểu mẫu khảo sát trình độ đầu vào...
      </div>
    );
  }

  const answeredCount = Object.keys(answers).length;
  const totalQuestions = assessment.questions.length;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (answeredCount < totalQuestions) {
      setError('Vui lòng chọn mức độ phù hợp cho tất cả 6 mục khảo sát trước khi gửi.');
      return;
    }
    setError('');
    setSubmitting(true);
    try {
      const ansList = assessment.questions.map((_, idx) => answers[idx]);
      const res = await apiFetch<SubmitResult>('/onboarding/assessment', {
        method: 'POST',
        body: JSON.stringify({
          background,
          learning_goal: learningGoal,
          answers: ansList,
          auto_enroll: autoEnroll,
        }),
      });
      setResult(res);
      await refreshUser();
    } catch (ex) {
      setError(ex instanceof Error ? ex.message : 'Không thể gửi biểu mẫu khảo sát.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleEnrollToggle = async (courseId: number) => {
    await apiFetch(`/courses/${courseId}/enroll`, { method: 'POST' });
    setResult((prev) =>
      prev
        ? {
            ...prev,
            recommended_courses: prev.recommended_courses.map((c) =>
              c.id === courseId ? { ...c, enrolled: !c.enrolled } : c
            ),
          }
        : prev
    );
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      <div className="pb-5 border-b border-slate-200">
        <h1 className="text-[24px] sm:text-[28px] font-bold tracking-[-0.02em] text-slate-950 flex items-center gap-2">
          <Compass className="w-6 h-6 text-[#1D4ED8]" />
          Khảo sát trình độ đầu vào &amp; Gợi ý lộ trình học
        </h1>
        <p className="text-[14px] text-slate-600 mt-1 leading-relaxed">
          Không phải bài kiểm tra đúng/sai. Chọn mức độ mô tả đúng nền tảng hiện tại của bạn (theo khung điều kiện tiên quyết của Google ML Crash Course) để hệ thống gợi ý khóa học và bài tập chuẩn bị phù hợp.
        </p>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-[13px]">
          {error}
        </div>
      )}

      {!result ? (
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Step 1: Background & Goal */}
          <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-5">
            <div>
              <h2 className="text-[16px] font-bold text-slate-950 mb-2.5">
                1. Khóa học phù hợp với bạn ở mức nào?
              </h2>
              <div className="space-y-2">
                {assessment.background_options.map((opt) => (
                  <label
                    key={opt.id}
                    className={`flex items-center gap-3 p-3.5 rounded-lg border cursor-pointer transition-colors ease-lab text-[14px] ${
                      background === opt.id
                        ? 'bg-blue-50/80 border-[#1D4ED8] text-slate-950 font-medium'
                        : 'bg-white border-slate-200 text-slate-700 hover:bg-slate-50'
                    }`}
                  >
                    <input
                      type="radio"
                      name="background"
                      checked={background === opt.id}
                      onChange={() => setBackground(opt.id)}
                      className="accent-[#1D4ED8]"
                    />
                    {opt.label}
                  </label>
                ))}
              </div>
            </div>

            <div className="pt-2 border-t border-slate-200">
              <h2 className="text-[16px] font-bold text-slate-950 mb-2.5">
                2. Mục tiêu học tập ưu tiên của bạn
              </h2>
              <div className="space-y-2">
                {assessment.goal_options.map((opt) => (
                  <label
                    key={opt.id}
                    className={`flex items-center gap-3 p-3.5 rounded-lg border cursor-pointer transition-colors ease-lab text-[14px] ${
                      learningGoal === opt.id
                        ? 'bg-blue-50/80 border-[#1D4ED8] text-slate-950 font-medium'
                        : 'bg-white border-slate-200 text-slate-700 hover:bg-slate-50'
                    }`}
                  >
                    <input
                      type="radio"
                      name="learning_goal"
                      checked={learningGoal === opt.id}
                      onChange={() => setLearningGoal(opt.id)}
                      className="accent-[#1D4ED8]"
                    />
                    {opt.label}
                  </label>
                ))}
              </div>
            </div>
          </div>

          {/* Step 2: 6 General Readiness Questions */}
          <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 pb-3">
              <h2 className="text-[16px] font-bold text-slate-950">
                3. Tự đánh giá kiến thức &amp; kỹ năng nền ({answeredCount}/{totalQuestions})
              </h2>
              <span className="text-[13px] text-slate-500">
                Chọn phương án mô tả đúng nhất với bạn
              </span>
            </div>

            <div className="divide-y divide-slate-200">
              {assessment.questions.map((q, qIdx) => (
                <div key={q.id} className="py-5 first:pt-0 space-y-2.5">
                  <div className="inline-block text-[12px] font-semibold px-2.5 py-0.5 rounded bg-blue-50 text-[#1D4ED8] border border-blue-200">
                    {q.topic_label}
                  </div>
                  <div className="font-semibold text-[15px] text-slate-950">
                    Mục {qIdx + 1}: {q.question}
                  </div>
                  <p className="text-[13px] text-slate-500">{q.helper_text}</p>
                  <div className="grid sm:grid-cols-2 gap-2 pt-1">
                    {q.options.map((opt, oIdx) => {
                      const selected = answers[qIdx] === oIdx;
                      return (
                        <button
                          key={oIdx}
                          type="button"
                          onClick={() => setAnswers((prev) => ({ ...prev, [qIdx]: oIdx }))}
                          className={`w-full text-left px-4 py-2.5 rounded-lg border text-[13px] transition-colors ease-lab ${
                            selected
                              ? 'bg-blue-50 border-[#1D4ED8] text-[#1D4ED8] font-medium'
                              : 'bg-white border-slate-200 text-slate-700 hover:bg-slate-50 hover:border-slate-300'
                          }`}
                        >
                          {opt}
                        </button>
                      );
                    })}
                  </div>
                </div>
              ))}
            </div>

            <label className="flex items-center gap-2.5 pt-2 text-[14px] text-slate-700 cursor-pointer">
              <input
                type="checkbox"
                checked={autoEnroll}
                onChange={(e) => setAutoEnroll(e.target.checked)}
                className="accent-[#1D4ED8]"
              />
              Tự động ghi danh vào các khóa học được hệ thống đề xuất
            </label>

            <div className="pt-2">
              <button
                type="submit"
                disabled={submitting}
                className="px-6 py-3 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white font-semibold text-[14px] transition-colors ease-lab disabled:opacity-50"
              >
                {submitting ? 'Đang xây dựng lộ trình...' : 'Hoàn tất khảo sát & Nhận lộ trình khóa học'}
              </button>
            </div>
          </div>
        </form>
      ) : (
        <div className="space-y-6">
          {/* Summary Banner */}
          <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <div className="text-[13px] font-semibold text-[#1D4ED8]">
                  Lộ trình đề xuất theo nền tảng của bạn
                </div>
                <h2 className="text-[22px] font-bold text-slate-950 mt-0.5 tabular-nums">
                  Trình độ: {result.level_label} · Mức độ sẵn sàng: {result.score_pct}%
                </h2>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => setResult(null)}
                  className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-lg bg-white border border-slate-300 hover:bg-slate-50 text-slate-800 font-semibold text-[13px] transition-colors ease-lab"
                >
                  <RotateCcw className="w-3.5 h-3.5" /> Khảo sát lại
                </button>
                <button
                  type="button"
                  onClick={() => navigate('/dashboard')}
                  className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white font-semibold text-[14px] transition-colors ease-lab"
                >
                  Đi tới Dashboard tiến độ <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </div>
            <p className="text-[14px] text-slate-600">{result.summary}</p>
          </div>

          {/* Recommended Courses */}
          <div className="space-y-3">
            <h2 className="text-[18px] font-bold text-slate-950">
              Các khóa học cần thiết được đề xuất cho bạn
            </h2>
            <div className="grid md:grid-cols-3 gap-4">
              {result.recommended_courses.map((c) => (
                <div
                  key={c.id}
                  className="bg-white border border-slate-200 rounded-xl p-5 flex flex-col justify-between space-y-4"
                >
                  <div>
                    <div className="text-[12px] font-medium text-slate-500 tabular-nums">
                      {c.level_label} · {c.estimated_hours} giờ · {c.total_lessons} bài giảng
                    </div>
                    <h3 className="text-[16px] font-bold text-slate-950 mt-1">{c.title}</h3>
                    <p className="text-[13px] text-slate-600 mt-2 leading-relaxed">{c.reason}</p>
                  </div>
                  <div className="flex items-center justify-between gap-2 pt-3 border-t border-slate-100">
                    <button
                      type="button"
                      onClick={() => handleEnrollToggle(c.id)}
                      className={`px-3 py-1.5 rounded-lg text-[12px] font-semibold transition-colors ease-lab ${
                        c.enrolled
                          ? 'bg-emerald-50 text-emerald-800 border border-emerald-200'
                          : 'bg-slate-100 hover:bg-slate-200 text-slate-900'
                      }`}
                    >
                      {c.enrolled ? 'Đã ghi danh' : 'Ghi danh ngay'}
                    </button>
                    <Link
                      to={`/courses/${c.slug}`}
                      className="inline-flex items-center gap-1 text-[13px] font-semibold text-[#1D4ED8] hover:text-[#1E40AF]"
                    >
                      <BookOpen className="w-3.5 h-3.5" /> Vào học
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Prework Readiness Checklist */}
          <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-3">
            <h2 className="text-[16px] font-bold text-slate-950">
              Gợi ý chuẩn bị kiến thức trước khi học (Prework Checklist)
            </h2>
            <div className="divide-y divide-slate-200">
              {result.details.map((det) => {
                const isReady = det.status === 'ready';
                return (
                  <div key={det.id} className="py-3.5 first:pt-0 last:pb-0 flex flex-wrap items-center justify-between gap-3 text-[13px]">
                    <div className="space-y-1">
                      <div className="font-semibold text-slate-950 flex items-center gap-2">
                        <CheckCircle2
                          className={`w-4 h-4 shrink-0 ${
                            isReady ? 'text-emerald-600' : 'text-[#1D4ED8]'
                          }`}
                        />
                        <span>{det.topic_label}</span>
                        <span
                          className={`text-[11px] font-semibold px-2 py-0.5 rounded border ${
                            isReady
                              ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
                              : 'bg-amber-50 text-amber-800 border-amber-200'
                          }`}
                        >
                          {isReady ? 'Sẵn sàng' : 'Nên ôn trước'}
                        </span>
                      </div>
                      <div className="text-slate-500 pl-6">
                        Lựa chọn của bạn: {det.selected_label} · {det.advice}
                      </div>
                    </div>
                    <Link
                      to={det.action_url}
                      className="text-[12px] font-semibold text-[#1D4ED8] hover:underline shrink-0"
                    >
                      Mở tài liệu
                    </Link>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
