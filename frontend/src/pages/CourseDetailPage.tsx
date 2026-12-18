import { useEffect, useState } from 'react';
import { Link, useParams, useSearchParams } from 'react-router-dom';
import {
  ArrowLeft,
  BookOpen,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Circle,
  Code2,
  ExternalLink,
  HelpCircle,
  Play,
  RotateCcw,
  Tag,
  Terminal,
  Video,
} from 'lucide-react';
import { apiFetch, LEVEL_LABELS } from '../api';
import { useAuth } from '../AuthContext';
import { LessonInteractiveWidget } from '../components/LessonInteractiveWidget';
import { MarkdownMath } from '../components/MarkdownMath';
import { LESSON_ENRICHMENTS, ML_GLOSSARY } from '../data/lessonEnrichments';
import { CourseDetail, ExecutionResult } from '../types';

function formatDuration(mins: number): string {
  const h = Math.floor(mins / 60);
  const m = mins % 60;
  if (h === 0) return `${m} phút`;
  if (m === 0) return `${h} giờ`;
  return `${h} giờ ${m} phút`;
}

type ParsedVideo =
  | { kind: 'youtube'; embedUrl: string; watchUrl: string }
  | { kind: 'file'; src: string; watchUrl: string }
  | { kind: 'link'; watchUrl: string };

function parseLessonVideo(url?: string): ParsedVideo | null {
  const raw = (url || '').trim();
  if (!raw) return null;
  const ytMatch = raw.match(
    /(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/|youtube\.com\/shorts\/)([A-Za-z0-9_-]{11})/
  );
  if (ytMatch) {
    return {
      kind: 'youtube',
      embedUrl: `https://www.youtube.com/embed/${ytMatch[1]}?rel=0`,
      watchUrl: raw,
    };
  }
  if (raw.startsWith('/api/videos/') || /\.(mp4|webm|ogg)(\?.*)?$/i.test(raw)) {
    return {
      kind: 'file',
      src: raw,
      watchUrl: raw,
    };
  }
  return { kind: 'link', watchUrl: raw };
}

export function CourseDetailPage() {
  const { slug } = useParams<{ slug: string }>();
  const [searchParams] = useSearchParams();
  const { user, refreshUser } = useAuth();

  const [course, setCourse] = useState<CourseDetail | null>(null);
  const [selectedLessonSlug, setSelectedLessonSlug] = useState<string>('');
  const [activeMode, setActiveMode] = useState<'lesson' | 'quiz'>('lesson');
  const [loading, setLoading] = useState(true);

  const [exampleResult, setExampleResult] = useState<ExecutionResult | null>(null);
  const [runningExample, setRunningExample] = useState(false);
  const [quickChecks, setQuickChecks] = useState<Record<string, number>>({});
  const [selectedGlossaryKey, setSelectedGlossaryKey] = useState<string | null>(null);

  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [quizResult, setQuizResult] = useState<{
    score: number;
    correct_count: number;
    total_count: number;
    xp_earned: number;
    details: { id: string; selected_index: number; correct_index: number; is_correct: boolean; explanation: string }[];
  } | null>(null);
  const [submittingQuiz, setSubmittingQuiz] = useState(false);

  const loadCourse = () => {
    if (!slug) return;
    apiFetch<CourseDetail>(`/courses/${slug}`)
      .then((c) => {
        setCourse(c);
        const qTab = searchParams.get('tab');
        const qLesson = searchParams.get('lesson');
        if (qTab === 'quiz') setActiveMode('quiz');
        if (qLesson && c.lessons.some((l) => l.slug === qLesson)) {
          setSelectedLessonSlug(qLesson);
        } else if (c.lessons.length > 0 && !selectedLessonSlug) {
          setSelectedLessonSlug(c.lessons[0].slug);
        }
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadCourse();
  }, [slug]);

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-10 text-[14px] text-slate-500">
        Đang tải khóa học...
      </div>
    );
  }
  if (!course) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-10 text-[14px] text-rose-600">
        Không tìm thấy khóa học.
      </div>
    );
  }

  const activeLessonIndex = course.lessons.findIndex((l) => l.slug === selectedLessonSlug);
  const resolvedIndex = activeLessonIndex >= 0 ? activeLessonIndex : 0;
  const activeLesson = course.lessons[resolvedIndex] || null;
  const prevLesson = resolvedIndex > 0 ? course.lessons[resolvedIndex - 1] : null;
  const nextLesson = resolvedIndex < course.lessons.length - 1 ? course.lessons[resolvedIndex + 1] : null;
  const activeQuiz = course.quizzes[0] || null;
  const lessonMinutes = course.lesson_minutes ?? course.lessons.reduce((a, l) => a + l.duration_minutes, 0);
  const totalMinutes = course.total_minutes ?? lessonMinutes + course.problems.length * 15 + course.quizzes.length * 10;
  const enrichment = activeLesson ? LESSON_ENRICHMENTS[activeLesson.slug] : undefined;

  const handleToggleComplete = async (lessonId: number) => {
    if (!user) return;
    await apiFetch(`/lessons/${lessonId}/complete`, { method: 'POST' });
    loadCourse();
    refreshUser();
  };

  const handleRunExample = async (code: string) => {
    setRunningExample(true);
    try {
      const res = await apiFetch<ExecutionResult>('/playground/run', {
        method: 'POST',
        body: JSON.stringify({ code }),
      });
      setExampleResult(res);
    } finally {
      setRunningExample(false);
    }
  };

  const handleSubmitQuiz = async () => {
    if (!activeQuiz || !user) return;
    const ansArray = activeQuiz.questions.map((_, idx) => answers[idx] ?? -1);
    if (ansArray.some((a) => a < 0)) return;
    setSubmittingQuiz(true);
    try {
      const res = await apiFetch<NonNullable<typeof quizResult>>(`/quizzes/${activeQuiz.id}/submit`, {
        method: 'POST',
        body: JSON.stringify({ answers: ansArray }),
      });
      setQuizResult(res);
      refreshUser();
    } finally {
      setSubmittingQuiz(false);
    }
  };

  const handleToggleEnroll = async () => {
    if (!course || !user) return;
    await apiFetch(`/courses/${course.id}/enroll`, { method: 'POST' });
    loadCourse();
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3 pb-4 border-b border-slate-200">
        <div className="space-y-1">
          <Link
            to="/courses"
            className="inline-flex items-center gap-1 text-[13px] text-slate-500 hover:text-[#1D4ED8] transition-colors ease-lab"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Quay lại danh sách khóa học
          </Link>
          <h1 className="text-[22px] sm:text-[26px] font-bold tracking-[-0.02em] text-slate-950">
            {course.title}
          </h1>
        </div>
        <div className="flex items-center gap-3">
          <span className="text-[13px] font-medium text-slate-600 tabular-nums">
            {LEVEL_LABELS[course.level] || course.level} · {lessonMinutes} phút bài giảng · Tổng ~{formatDuration(totalMinutes)}
          </span>
          {user && (
            <button
              type="button"
              onClick={handleToggleEnroll}
              className={`px-3.5 py-1.5 rounded-lg text-[13px] font-semibold transition-colors ease-lab ${
                course.enrolled
                  ? 'bg-emerald-50 text-emerald-800 border border-emerald-200'
                  : 'bg-[#1D4ED8] hover:bg-[#1E40AF] text-white'
              }`}
            >
              {course.enrolled ? 'Đã ghi danh' : 'Ghi danh khóa học'}
            </button>
          )}
        </div>
      </div>

      <div className="grid lg:grid-cols-12 gap-6 items-start">
        {/* Syllabus Sidebar */}
        <aside className="lg:col-span-4 bg-white border border-slate-200 rounded-xl p-4 space-y-5">
          <div>
            <h2 className="text-[13px] font-semibold text-slate-700 mb-2.5 flex items-center gap-1.5">
              <BookOpen className="w-4 h-4 text-[#1D4ED8]" /> Nội dung bài giảng
            </h2>
            <div className="divide-y divide-slate-100 border border-slate-200 rounded-lg overflow-hidden">
              {course.lessons.map((les, idx) => {
                const isSelected = activeMode === 'lesson' && activeLesson?.id === les.id;
                return (
                  <button
                    key={les.id}
                    type="button"
                    onClick={() => {
                      setActiveMode('lesson');
                      setSelectedLessonSlug(les.slug);
                      setExampleResult(null);
                      setSelectedGlossaryKey(null);
                    }}
                    className={`w-full text-left px-3.5 py-3 text-[13px] flex items-start gap-2.5 transition-colors ease-lab ${
                      isSelected ? 'bg-blue-50/80 text-[#1D4ED8]' : 'bg-white text-slate-700 hover:bg-slate-50'
                    }`}
                  >
                    {les.completed ? (
                      <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                    ) : (
                      <Circle className="w-4 h-4 text-slate-300 shrink-0 mt-0.5" />
                    )}
                    <div className="flex-1">
                      <div className="font-semibold leading-snug">
                        {/^(Bài|Chương|Phần)\s/i.test(les.title) ? les.title : `${idx + 1}. ${les.title}`}
                      </div>
                      <div className="text-[12px] text-slate-500 mt-0.5 tabular-nums flex items-center gap-2">
                        <span>{les.duration_minutes} phút</span>
                        {les.video_url && (
                          <span className="inline-flex items-center gap-1 text-[#1D4ED8] font-medium">
                            <Video className="w-3 h-3" /> Video
                          </span>
                        )}
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          {activeQuiz && (
            <div>
              <h2 className="text-[13px] font-semibold text-slate-700 mb-2 flex items-center gap-1.5">
                <HelpCircle className="w-4 h-4 text-[#1D4ED8]" /> Kiểm tra kiến thức
              </h2>
              <button
                type="button"
                onClick={() => setActiveMode('quiz')}
                className={`w-full text-left px-3.5 py-3 rounded-lg border text-[13px] transition-colors ease-lab ${
                  activeMode === 'quiz'
                    ? 'bg-blue-50/80 border-[#1D4ED8]/40 text-[#1D4ED8]'
                    : 'bg-slate-50 border-slate-200 text-slate-800 hover:bg-slate-100'
                }`}
              >
                <div className="font-semibold">{activeQuiz.title}</div>
                <div className="text-[12px] text-slate-500 mt-0.5 tabular-nums">
                  {activeQuiz.questions.length} câu hỏi trắc nghiệm · ~10 phút
                  {activeQuiz.last_attempt ? ` · Điểm gần nhất: ${activeQuiz.last_attempt.score}%` : ''}
                </div>
              </button>
            </div>
          )}

          {course.problems.length > 0 && (
            <div>
              <h2 className="text-[13px] font-semibold text-slate-700 mb-2 flex items-center gap-1.5">
                <Code2 className="w-4 h-4 text-emerald-600" /> Bài tập lập trình liên quan
              </h2>
              <div className="divide-y divide-slate-100 border border-slate-200 rounded-lg overflow-hidden">
                {course.problems.map((p) => (
                  <Link
                    key={p.id}
                    to={`/problems/${p.slug}`}
                    className="block px-3.5 py-2.5 bg-white hover:bg-slate-50 text-[13px] transition-colors ease-lab"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-medium text-slate-900">{p.title}</span>
                      {p.solved && <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />}
                    </div>
                    <div className="text-[12px] text-slate-500 mt-0.5 tabular-nums">+{p.xp_reward} XP</div>
                  </Link>
                ))}
              </div>
            </div>
          )}
        </aside>

        {/* Main Content */}
        <main className="lg:col-span-8 bg-white border border-slate-200 rounded-xl p-6 sm:p-8">
          {activeMode === 'lesson' && activeLesson ? (
            <div className="space-y-6">
              <div className="flex flex-wrap items-center justify-between gap-3 pb-4 border-b border-slate-200">
                <div>
                  <h2 className="text-[20px] font-bold text-slate-950">{activeLesson.title}</h2>
                  <div className="text-[13px] text-slate-500 mt-1 tabular-nums">
                    Thời lượng ước tính: {activeLesson.duration_minutes} phút
                  </div>
                </div>
                {user ? (
                  <button
                    type="button"
                    onClick={() => handleToggleComplete(activeLesson.id)}
                    className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-[13px] font-semibold transition-colors ease-lab ${
                      activeLesson.completed
                        ? 'bg-emerald-50 text-emerald-800 border border-emerald-200'
                        : 'bg-slate-50 hover:bg-slate-100 text-slate-800 border border-slate-300'
                    }`}
                  >
                    <CheckCircle2 className="w-4 h-4" />
                    {activeLesson.completed ? 'Đã hoàn thành' : 'Đánh dấu hoàn thành'}
                  </button>
                ) : (
                  <Link to="/auth" className="text-[13px] font-semibold text-[#1D4ED8] hover:underline">
                    Đăng nhập để lưu tiến độ
                  </Link>
                )}
              </div>

              {(() => {
                const parsedVideo = parseLessonVideo(activeLesson.video_url);
                if (!parsedVideo) return null;
                return (
                  <div className="border border-slate-200 rounded-xl overflow-hidden bg-slate-50">
                    <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5 bg-white border-b border-slate-200">
                      <div className="flex items-center gap-2 min-w-0">
                        <Video className="w-4 h-4 text-[#1D4ED8] shrink-0" />
                        <span className="text-[11px] font-semibold px-2 py-0.5 rounded bg-blue-50 text-[#1D4ED8] border border-blue-200 shrink-0">
                          {parsedVideo.kind === 'file' ? 'Video gốc TensorLab' : 'Video bài giảng'}
                        </span>
                        <span className="text-[13px] font-medium text-slate-800 truncate">
                          {activeLesson.video_title || 'Video minh họa trực quan'}
                        </span>
                      </div>
                      <a
                        href={parsedVideo.watchUrl}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-[12px] font-semibold text-[#1D4ED8] hover:underline shrink-0"
                      >
                        {parsedVideo.kind === 'youtube' ? 'Mở trên YouTube' : 'Mở video'}
                        <ExternalLink className="w-3.5 h-3.5" />
                      </a>
                    </div>
                    {parsedVideo.kind === 'youtube' ? (
                      <div className="aspect-video w-full bg-[#0E1117]">
                        <iframe
                          key={parsedVideo.embedUrl}
                          src={parsedVideo.embedUrl}
                          title={activeLesson.video_title || activeLesson.title}
                          className="w-full h-full"
                          allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                          allowFullScreen
                          loading="lazy"
                        />
                      </div>
                    ) : parsedVideo.kind === 'file' ? (
                      <div className="aspect-video w-full bg-[#0E1117]">
                        <video
                          key={parsedVideo.src}
                          src={parsedVideo.src}
                          controls
                          playsInline
                          preload="metadata"
                          className="w-full h-full"
                        />
                      </div>
                    ) : null}
                  </div>
                );
              })()}

              <MarkdownMath content={activeLesson.content_md} />

              <LessonInteractiveWidget lessonSlug={activeLesson.slug} />

              {activeLesson.code_example && (
                <div className="bg-[#0E1117] border border-slate-800 rounded-xl overflow-hidden">
                  <div className="flex items-center justify-between px-4 py-2.5 bg-[#161B22] border-b border-slate-800">
                    <span className="text-[13px] font-medium text-slate-200 flex items-center gap-1.5">
                      <Terminal className="w-4 h-4 text-sky-400" /> Ví dụ minh họa chạy trực tiếp
                    </span>
                    <button
                      type="button"
                      disabled={runningExample}
                      onClick={() => handleRunExample(activeLesson.code_example)}
                      className="inline-flex items-center gap-1.5 px-3 py-1 rounded-md bg-[#1D4ED8] hover:bg-[#1E40AF] text-white text-[13px] font-semibold transition-colors ease-lab disabled:opacity-50"
                    >
                      <Play className="w-3.5 h-3.5" />
                      {runningExample ? 'Đang chạy...' : 'Chạy ví dụ'}
                    </button>
                  </div>
                  <pre className="p-4 text-[13px] font-mono text-slate-100 overflow-x-auto">
                    {activeLesson.code_example}
                  </pre>
                  {exampleResult && (
                    <div className="px-4 py-3 border-t border-slate-800 bg-[#090C10] text-[13px] font-mono">
                      <div className="text-[12px] text-slate-400 mb-1 tabular-nums">
                        Kết quả ({exampleResult.runtime_ms} ms)
                      </div>
                      <pre className="text-emerald-400 whitespace-pre-wrap">
                        {exampleResult.stdout || exampleResult.stderr || 'Hoàn thành'}
                      </pre>
                    </div>
                  )}
                </div>
              )}

              {enrichment?.quickCheck && (
                <div className="bg-slate-50 border border-slate-200 rounded-xl p-5 space-y-3">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[13px] font-bold text-slate-950 flex items-center gap-1.5">
                      <HelpCircle className="w-4 h-4 text-[#1D4ED8]" /> Kiểm tra hiểu bài nhanh
                    </span>
                    {quickChecks[activeLesson.slug] !== undefined && (
                      <button
                        type="button"
                        onClick={() =>
                          setQuickChecks((prev) => {
                            const next = { ...prev };
                            delete next[activeLesson.slug];
                            return next;
                          })
                        }
                        className="inline-flex items-center gap-1 text-[12px] font-medium text-slate-500 hover:text-[#1D4ED8]"
                      >
                        <RotateCcw className="w-3 h-3" /> Thử lại
                      </button>
                    )}
                  </div>
                  <div className="text-[14px] font-semibold text-slate-900">
                    {enrichment.quickCheck.question}
                  </div>
                  <div className="space-y-2">
                    {enrichment.quickCheck.options.map((opt, idx) => {
                      const picked = quickChecks[activeLesson.slug];
                      const isPicked = picked === idx;
                      let cls =
                        'bg-white border-slate-200 text-slate-700 hover:border-slate-300 hover:bg-slate-100/70';
                      if (picked !== undefined) {
                        if (isPicked && opt.isCorrect) {
                          cls = 'bg-emerald-50 border-emerald-400 text-emerald-950 font-medium';
                        } else if (isPicked && !opt.isCorrect) {
                          cls = 'bg-rose-50 border-rose-300 text-rose-900';
                        } else if (opt.isCorrect) {
                          cls = 'bg-emerald-50/60 border-emerald-200 text-emerald-900';
                        }
                      }
                      return (
                        <button
                          key={idx}
                          type="button"
                          onClick={() =>
                            setQuickChecks((prev) => ({ ...prev, [activeLesson.slug]: idx }))
                          }
                          className={`w-full text-left px-3.5 py-2.5 rounded-lg border text-[13px] transition-colors ease-lab ${cls}`}
                        >
                          {opt.text}
                        </button>
                      );
                    })}
                  </div>
                  {quickChecks[activeLesson.slug] !== undefined && (
                    <div
                      className={`text-[13px] rounded-lg border p-3 ${
                        enrichment.quickCheck.options[quickChecks[activeLesson.slug]]?.isCorrect
                          ? 'bg-emerald-50 border-emerald-200 text-emerald-900'
                          : 'bg-amber-50 border-amber-200 text-amber-900'
                      }`}
                    >
                      {enrichment.quickCheck.options[quickChecks[activeLesson.slug]]?.feedback}
                    </div>
                  )}
                </div>
              )}

              {enrichment?.glossary && enrichment.glossary.length > 0 && (
                <div className="bg-white border border-slate-200 rounded-xl p-4 space-y-3">
                  <div className="text-[13px] font-bold text-slate-900 flex items-center gap-1.5">
                    <Tag className="w-4 h-4 text-[#1D4ED8]" /> Từ khóa bài học (Bấm để xem giải thích Việt - Anh)
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {enrichment.glossary.map((key) => {
                      const entry = ML_GLOSSARY[key];
                      if (!entry) return null;
                      const active = selectedGlossaryKey === key;
                      return (
                        <button
                          key={key}
                          type="button"
                          onClick={() => setSelectedGlossaryKey(active ? null : key)}
                          className={`px-3 py-1.5 rounded-lg border text-[12px] font-medium transition-colors ease-lab ${
                            active
                              ? 'bg-[#1D4ED8] border-[#1D4ED8] text-white'
                              : 'bg-slate-50 border-slate-200 text-slate-700 hover:border-[#1D4ED8]/50 hover:text-[#1D4ED8]'
                          }`}
                        >
                          {entry.termVi} ({entry.termEn})
                        </button>
                      );
                    })}
                  </div>
                  {selectedGlossaryKey && ML_GLOSSARY[selectedGlossaryKey] && (
                    <div className="p-3 rounded-lg bg-blue-50/70 border border-blue-200 text-[13px] text-slate-800">
                      <strong className="text-[#1D4ED8]">
                        {ML_GLOSSARY[selectedGlossaryKey].termVi} ({ML_GLOSSARY[selectedGlossaryKey].termEn}):{' '}
                      </strong>
                      {ML_GLOSSARY[selectedGlossaryKey].definition}
                    </div>
                  )}
                </div>
              )}

              <div className="flex flex-wrap items-center justify-between gap-3 pt-4 border-t border-slate-200">
                {prevLesson ? (
                  <button
                    type="button"
                    onClick={() => {
                      setSelectedLessonSlug(prevLesson.slug);
                      setExampleResult(null);
                      setSelectedGlossaryKey(null);
                    }}
                    className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-[13px] font-semibold text-slate-800 transition-colors ease-lab"
                  >
                    <ChevronLeft className="w-4 h-4" /> Bài trước
                  </button>
                ) : (
                  <span />
                )}

                {nextLesson ? (
                  <button
                    type="button"
                    onClick={() => {
                      setSelectedLessonSlug(nextLesson.slug);
                      setExampleResult(null);
                      setSelectedGlossaryKey(null);
                    }}
                    className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white text-[13px] font-semibold transition-colors ease-lab"
                  >
                    Bài tiếp theo <ChevronRight className="w-4 h-4" />
                  </button>
                ) : activeQuiz ? (
                  <button
                    type="button"
                    onClick={() => setActiveMode('quiz')}
                    className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white text-[13px] font-semibold transition-colors ease-lab"
                  >
                    <HelpCircle className="w-4 h-4" /> Làm bài kiểm tra cuối khóa
                  </button>
                ) : null}
              </div>
            </div>
          ) : activeMode === 'quiz' && activeQuiz ? (
            <div className="space-y-6">
              <div className="pb-4 border-b border-slate-200">
                <h2 className="text-[20px] font-bold text-slate-950">{activeQuiz.title}</h2>
                <p className="text-[14px] text-slate-600 mt-1">
                  Trả lời tất cả câu hỏi để kiểm tra mức độ nắm vững kiến thức lý thuyết.
                </p>
              </div>

              <div className="divide-y divide-slate-200">
                {activeQuiz.questions.map((q, qIdx) => {
                  const detail = quizResult?.details.find((d) => d.id === q.id);
                  return (
                    <div key={q.id} className="py-5 first:pt-0 space-y-3">
                      <div className="font-semibold text-[15px] text-slate-950">
                        Câu {qIdx + 1}: {q.question}
                      </div>
                      <div className="space-y-2">
                        {q.options.map((opt, oIdx) => {
                          const selected = answers[qIdx] === oIdx;
                          let style =
                            'bg-white border-slate-200 text-slate-700 hover:border-slate-400 hover:bg-slate-50';
                          if (detail) {
                            if (oIdx === detail.correct_index) {
                              style = 'bg-emerald-50 border-emerald-400 text-emerald-950 font-medium';
                            } else if (selected && !detail.is_correct) {
                              style = 'bg-rose-50 border-rose-300 text-rose-900';
                            }
                          } else if (selected) {
                            style = 'bg-blue-50 border-[#1D4ED8] text-[#1D4ED8] font-medium';
                          }
                          return (
                            <button
                              key={oIdx}
                              type="button"
                              onClick={() => setAnswers((prev) => ({ ...prev, [qIdx]: oIdx }))}
                              className={`w-full text-left px-4 py-2.5 rounded-lg border text-[14px] transition-colors ease-lab ${style}`}
                            >
                              {opt}
                            </button>
                          );
                        })}
                      </div>
                      {detail && (
                        <div className="text-[13px] text-slate-700 bg-slate-50 border border-slate-200 rounded-lg p-3">
                          <strong className="text-slate-950">Giải thích: </strong>
                          {detail.explanation}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>

              {!user ? (
                <Link
                  to="/auth"
                  className="inline-block px-4 py-2.5 rounded-lg bg-[#1D4ED8] text-white font-semibold text-[14px]"
                >
                  Đăng nhập để nộp bài kiểm tra
                </Link>
              ) : (
                <div className="flex flex-wrap items-center justify-between gap-4 pt-2">
                  <button
                    type="button"
                    disabled={
                      submittingQuiz ||
                      Object.keys(answers).length < activeQuiz.questions.length
                    }
                    onClick={handleSubmitQuiz}
                    className="px-5 py-2.5 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white font-semibold text-[14px] transition-colors ease-lab disabled:opacity-40"
                  >
                    {submittingQuiz ? 'Đang chấm...' : 'Nộp bài kiểm tra'}
                  </button>

                  {quizResult && (
                    <div className="px-4 py-2 rounded-lg bg-slate-50 border border-slate-200 text-[14px] tabular-nums">
                      Kết quả:{' '}
                      <strong className="text-[#1D4ED8]">
                        {quizResult.correct_count}/{quizResult.total_count} ({quizResult.score}%)
                      </strong>
                      {quizResult.xp_earned > 0 && (
                        <span className="ml-2 text-emerald-700 font-semibold">
                          +{quizResult.xp_earned} XP
                        </span>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>
          ) : null}
        </main>
      </div>
    </div>
  );
}
