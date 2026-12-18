import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  BookOpen,
  CheckCircle2,
  Database,
  Eye,
  FileText,
  History,
  Lightbulb,
} from 'lucide-react';
import { apiFetch, DOMAIN_LABELS, LEVEL_LABELS } from '../api';
import { useAuth } from '../AuthContext';
import { CodeWorkbench } from '../components/CodeWorkbench';
import { MarkdownMath } from '../components/MarkdownMath';
import { DatasetDetail, ExecutionResult, ProblemDetail } from '../types';

export function ProblemWorkspacePage() {
  const { slug } = useParams<{ slug: string }>();
  const { user, refreshUser } = useAuth();
  const navigate = useNavigate();

  const [problem, setProblem] = useState<ProblemDetail | null>(null);
  const [datasetPreview, setDatasetPreview] = useState<DatasetDetail | null>(null);
  const [code, setCode] = useState('');
  const [leftTab, setLeftTab] = useState<'desc' | 'hints' | 'dataset' | 'history' | 'solution'>('desc');
  const [result, setResult] = useState<ExecutionResult | null>(null);
  const [running, setRunning] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [solutionCode, setSolutionCode] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const draftKey = slug ? `tensorlab_draft_${slug}` : '';

  const handleCodeChange = (val: string) => {
    setCode(val);
    if (draftKey) {
      localStorage.setItem(draftKey, val);
    }
  };

  const loadProblem = () => {
    if (!slug) return;
    apiFetch<ProblemDetail>(`/problems/${slug}`)
      .then((p) => {
        setProblem(p);
        const savedDraft = draftKey ? localStorage.getItem(draftKey) : null;
        setCode((prev) => prev || savedDraft || p.starter_code);
        if (p.solution_code) setSolutionCode(p.solution_code);
        if (p.dataset) {
          apiFetch<DatasetDetail>(`/datasets/${p.dataset.slug}`)
            .then(setDatasetPreview)
            .catch(() => {});
        }
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    setCode('');
    setResult(null);
    setSolutionCode(null);
    setLeftTab('desc');
    loadProblem();
  }, [slug]);

  const handleRun = async () => {
    if (!problem) return;
    setRunning(true);
    try {
      const res = await apiFetch<ExecutionResult>(`/problems/${problem.slug}/run`, {
        method: 'POST',
        body: JSON.stringify({ code }),
      });
      setResult(res);
    } finally {
      setRunning(false);
    }
  };

  const handleSubmit = async () => {
    if (!problem) return;
    if (!user) {
      navigate('/auth');
      return;
    }
    setSubmitting(true);
    try {
      const res = await apiFetch<ExecutionResult>(`/problems/${problem.slug}/submit`, {
        method: 'POST',
        body: JSON.stringify({ code }),
      });
      setResult(res);
      loadProblem();
      refreshUser();
    } finally {
      setSubmitting(false);
    }
  };

  const handleRevealSolution = async () => {
    if (!problem) return;
    if (!solutionCode) {
      const detail = await apiFetch<ProblemDetail>(`/problems/${problem.slug}?include_solution=true`);
      setSolutionCode(detail.solution_code);
    }
    setLeftTab('solution');
  };

  if (loading) {
    return (
      <div className="px-6 py-10 text-[14px] text-slate-500">
        Đang khởi tạo môi trường thực hành...
      </div>
    );
  }
  if (!problem) {
    return <div className="px-6 py-10 text-[14px] text-rose-600">Không tìm thấy bài tập.</div>;
  }

  return (
    <div className="max-w-[1600px] mx-auto px-3 sm:px-5 py-4 space-y-3">
      {/* Top Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white border border-slate-200 rounded-xl px-4 py-2.5">
        <div className="flex items-center gap-3">
          <Link
            to="/problems"
            className="inline-flex items-center gap-1 text-[13px] font-medium text-slate-500 hover:text-[#1D4ED8] transition-colors ease-lab"
          >
            <ArrowLeft className="w-4 h-4" /> Bài tập
          </Link>
          <span className="text-slate-300">/</span>
          <h1 className="font-bold text-slate-950 text-[15px] sm:text-[16px]">{problem.title}</h1>
          <span className="text-[13px] font-medium text-slate-500">
            · {LEVEL_LABELS[problem.difficulty] || problem.difficulty}
          </span>
        </div>

        <div className="flex items-center gap-4 text-[13px] tabular-nums">
          {problem.course_slug && (
            <Link
              to={`/courses/${problem.course_slug}`}
              className="hidden md:inline-flex items-center gap-1.5 text-[#1D4ED8] hover:text-[#1E40AF] font-medium"
            >
              <BookOpen className="w-3.5 h-3.5" /> {problem.course_title}
            </Link>
          )}
          <span className="font-semibold text-slate-700">+{problem.xp_reward} XP</span>
        </div>
      </div>

      {/* Split Workspace */}
      <div className="grid lg:grid-cols-12 gap-4 items-stretch min-h-[760px]">
        {/* Left Reading Sheet */}
        <div className="lg:col-span-5 bg-white border border-slate-200 rounded-xl flex flex-col overflow-hidden">
          <div className="flex items-center overflow-x-auto bg-slate-50 border-b border-slate-200 px-2">
            {[
              { id: 'desc', label: 'Đề bài', icon: FileText },
              { id: 'hints', label: `Gợi ý (${problem.hints.length})`, icon: Lightbulb },
              ...(problem.dataset ? [{ id: 'dataset', label: 'Dữ liệu', icon: Database }] : []),
              { id: 'history', label: `Lịch sử (${problem.submissions.length})`, icon: History },
            ].map((t) => (
              <button
                key={t.id}
                type="button"
                onClick={() => setLeftTab(t.id as typeof leftTab)}
                className={`px-3 py-2.5 text-[13px] font-medium border-b-2 whitespace-nowrap flex items-center gap-1.5 transition-colors ease-lab ${
                  leftTab === t.id
                    ? 'border-[#1D4ED8] text-[#1D4ED8] font-semibold'
                    : 'border-transparent text-slate-600 hover:text-slate-900'
                }`}
              >
                <t.icon className="w-3.5 h-3.5" />
                {t.label}
              </button>
            ))}
            <button
              type="button"
              onClick={handleRevealSolution}
              className={`px-3 py-2.5 text-[13px] font-medium border-b-2 whitespace-nowrap flex items-center gap-1.5 transition-colors ease-lab ml-auto ${
                leftTab === 'solution'
                  ? 'border-[#1D4ED8] text-[#1D4ED8] font-semibold'
                  : 'border-transparent text-slate-600 hover:text-[#1D4ED8]'
              }`}
            >
              <Eye className="w-3.5 h-3.5" /> Lời giải mẫu
            </button>
          </div>

          <div className="p-5 flex-1 overflow-y-auto space-y-5 max-h-[760px]">
            {leftTab === 'desc' && (
              <>
                <div className="text-[13px] text-slate-500 tabular-nums">
                  {DOMAIN_LABELS[problem.skill_domain] || problem.skill_domain} ·{' '}
                  {problem.total_tests_count} kiểm thử ({problem.hidden_tests_count} test ẩn)
                </div>

                <MarkdownMath content={problem.description_md} />

                <div className="pt-4 border-t border-slate-200 space-y-2.5">
                  <h2 className="text-[13px] font-semibold text-slate-800">Test case công khai</h2>
                  <div className="divide-y divide-slate-200 border border-slate-200 rounded-lg overflow-hidden">
                    {problem.public_tests.map((tc, idx) => (
                      <div key={idx} className="bg-slate-50/70 p-3 text-[13px]">
                        <div className="flex justify-between font-semibold text-slate-900 mb-1.5">
                          <span>{tc.name}</span>
                          <span className="tabular-nums text-[#1D4ED8]">{tc.weight} điểm</span>
                        </div>
                        <pre className="text-[12px] font-mono text-slate-700 bg-white border border-slate-200 rounded p-2 overflow-x-auto">
                          {tc.code}
                        </pre>
                      </div>
                    ))}
                  </div>
                </div>
              </>
            )}

            {leftTab === 'hints' && (
              <div className="space-y-3">
                <h2 className="text-[15px] font-bold text-slate-950">Gợi ý từng bước</h2>
                <div className="divide-y divide-slate-200 border border-slate-200 rounded-lg">
                  {problem.hints.map((h, i) => (
                    <div key={i} className="p-3.5 text-[14px] text-slate-700 leading-relaxed">
                      <strong className="text-slate-950">Gợi ý {i + 1}: </strong>
                      {h}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {leftTab === 'dataset' && datasetPreview && (
              <div className="space-y-3">
                <div>
                  <h2 className="text-[15px] font-bold text-slate-950">{datasetPreview.name}</h2>
                  <p className="text-[13px] text-slate-600 mt-1 tabular-nums">
                    Gọi trong code:{' '}
                    <code className="text-[#1D4ED8] bg-slate-100 px-1.5 py-0.5 rounded font-mono">
                      load_dataset("{datasetPreview.slug}")
                    </code>{' '}
                    · {datasetPreview.row_count} dòng × {datasetPreview.col_count} cột
                  </p>
                </div>
                <div className="overflow-x-auto border border-slate-200 rounded-lg">
                  <table className="w-full text-[12px] text-left tabular-nums">
                    <thead className="bg-slate-50 text-slate-700">
                      <tr>
                        {datasetPreview.columns.map((c) => (
                          <th key={c.name} className="px-2.5 py-2 border-b border-slate-200 whitespace-nowrap font-semibold">
                            {c.name}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {datasetPreview.preview.slice(0, 8).map((row, rIdx) => (
                        <tr key={rIdx}>
                          {datasetPreview.columns.map((c) => (
                            <td key={c.name} className="px-2.5 py-1.5 text-slate-700 font-mono whitespace-nowrap">
                              {String(row[c.name] ?? '')}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {leftTab === 'history' && (
              <div className="space-y-2.5">
                {!user ? (
                  <p className="text-[13px] text-slate-500">Đăng nhập để lưu và xem lịch sử nộp bài.</p>
                ) : problem.submissions.length === 0 ? (
                  <p className="text-[13px] text-slate-500">Bạn chưa nộp bài lần nào cho bài tập này.</p>
                ) : (
                  <div className="divide-y divide-slate-200 border border-slate-200 rounded-lg">
                    {problem.submissions.map((s) => (
                      <div key={s.id} className="p-3.5 flex items-center justify-between text-[13px]">
                        <div>
                          <div className="flex items-center gap-2 font-semibold tabular-nums">
                            {s.status === 'passed' ? (
                              <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                            ) : null}
                            <span className={s.status === 'passed' ? 'text-emerald-700' : 'text-rose-700'}>
                              {s.score}/100 ({s.passed_tests}/{s.total_tests} test)
                            </span>
                          </div>
                          <div className="text-[12px] text-slate-500 mt-0.5 tabular-nums">
                            {new Date(s.created_at).toLocaleString('vi-VN')} · {s.runtime_ms} ms
                          </div>
                        </div>
                        <button
                          type="button"
                          onClick={() => setCode(s.code)}
                          className="px-3 py-1.5 rounded-lg bg-slate-50 hover:bg-slate-100 border border-slate-200 text-[#1D4ED8] text-[12px] font-semibold transition-colors ease-lab"
                        >
                          Nạp lại code
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {leftTab === 'solution' && (
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-[13px] font-semibold text-slate-800">
                    Lời giải tham khảo (100/100)
                  </span>
                  {solutionCode && (
                    <button
                      type="button"
                      onClick={() => setCode(solutionCode)}
                      className="px-3 py-1.5 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white text-[12px] font-semibold transition-colors ease-lab"
                    >
                      Chép vào Editor
                    </button>
                  )}
                </div>
                <pre className="p-4 rounded-xl bg-[#0E1117] border border-slate-800 text-[13px] font-mono text-slate-100 overflow-x-auto">
                  {solutionCode || 'Đang tải lời giải...'}
                </pre>
              </div>
            )}
          </div>
        </div>

        {/* Right Pane: CodeWorkbench */}
        <div className="lg:col-span-7">
          <CodeWorkbench
            code={code}
            onChange={handleCodeChange}
            onRun={handleRun}
            onSubmit={handleSubmit}
            onReset={() => {
              if (draftKey) localStorage.removeItem(draftKey);
              setCode(problem.starter_code);
            }}
            running={running}
            submitting={submitting}
            result={result}
            showSubmit={true}
            editorHeight="410px"
          />
        </div>
      </div>
    </div>
  );
}
