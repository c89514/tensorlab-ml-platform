import { useState } from 'react';
import Editor from '@monaco-editor/react';
import {
  AlertTriangle,
  BarChart3,
  CheckCircle2,
  Clock,
  Lock,
  Play,
  RotateCcw,
  Send,
  Terminal,
  XCircle,
} from 'lucide-react';
import { ExecutionResult } from '../types';
import { MetricVisualizer } from './MetricVisualizer';

interface CodeWorkbenchProps {
  code: string;
  onChange: (val: string) => void;
  onRun: () => Promise<void>;
  onSubmit?: () => Promise<void>;
  onReset?: () => void;
  running: boolean;
  submitting?: boolean;
  result: ExecutionResult | null;
  submitLabel?: string;
  showSubmit?: boolean;
  editorHeight?: string;
}

export function CodeWorkbench({
  code,
  onChange,
  onRun,
  onSubmit,
  onReset,
  running,
  submitting = false,
  result,
  submitLabel = 'Nộp bài & Chấm tự động',
  showSubmit = true,
  editorHeight = '420px',
}: CodeWorkbenchProps) {
  const [activeTab, setActiveTab] = useState<'tests' | 'console' | 'visual'>(
    showSubmit ? 'tests' : 'console'
  );
  const [fontSize, setFontSize] = useState(13);

  const handleRunClick = async () => {
    await onRun();
    setActiveTab('console');
  };

  const handleSubmitClick = async () => {
    if (!onSubmit) return;
    await onSubmit();
    setActiveTab('tests');
  };

  const busy = running || submitting;

  return (
    <div className="flex flex-col h-full bg-white border border-slate-200 rounded-xl overflow-hidden shadow-xs">
      {/* Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-2 px-3.5 py-2.5 bg-slate-50 border-b border-slate-200">
        <div className="flex items-center gap-3">
          <span className="text-[13px] font-medium text-slate-600 font-mono">
            Python 3.13 (NumPy / Pandas / Sklearn)
          </span>
          <div className="hidden sm:flex items-center border border-slate-200 rounded-md overflow-hidden bg-white text-[12px]">
            <button
              type="button"
              onClick={() => setFontSize((s) => Math.max(11, s - 1))}
              className="px-2 py-0.5 hover:bg-slate-100 text-slate-600 transition-colors ease-lab border-r border-slate-200"
              title="Giảm cỡ chữ"
            >
              A-
            </button>
            <button
              type="button"
              onClick={() => setFontSize((s) => Math.min(18, s + 1))}
              className="px-2 py-0.5 hover:bg-slate-100 text-slate-600 transition-colors ease-lab"
              title="Tăng cỡ chữ"
            >
              A+
            </button>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {onReset && (
            <button
              type="button"
              onClick={onReset}
              disabled={busy}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[13px] font-medium text-slate-600 hover:text-slate-900 hover:bg-slate-100 border border-slate-200 bg-white transition-colors ease-lab disabled:opacity-50"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              Đặt lại
            </button>
          )}
          <button
            type="button"
            onClick={handleRunClick}
            disabled={busy}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[13px] font-semibold bg-white hover:bg-slate-100 text-slate-800 border border-slate-300 transition-colors ease-lab disabled:opacity-50"
          >
            <Play className="w-3.5 h-3.5 text-[#1D4ED8]" />
            {running ? 'Đang chạy...' : 'Chạy thử'}
          </button>
          {showSubmit && onSubmit && (
            <button
              type="button"
              onClick={handleSubmitClick}
              disabled={busy}
              className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-[13px] font-semibold bg-[#1D4ED8] hover:bg-[#1E40AF] text-white transition-colors ease-lab disabled:opacity-50"
            >
              <Send className="w-3.5 h-3.5" />
              {submitting ? 'Đang chấm...' : submitLabel}
            </button>
          )}
        </div>
      </div>

      {/* Monaco Editor in crisp archival dark stage */}
      <div style={{ height: editorHeight }} className="bg-[#0E1117] border-b border-slate-200">
        <Editor
          height="100%"
          defaultLanguage="python"
          theme="vs-dark"
          value={code}
          onChange={(v) => onChange(v ?? '')}
          options={{
            fontSize,
            fontFamily: "'JetBrains Mono', monospace",
            minimap: { enabled: false },
            scrollBeyondLastLine: false,
            automaticLayout: true,
            tabSize: 4,
            padding: { top: 14, bottom: 14 },
          }}
        />
      </div>

      {/* Output Tabs */}
      <div className="flex items-center justify-between px-3.5 bg-slate-50 border-b border-slate-200">
        <div className="flex items-center gap-1">
          {showSubmit && (
            <button
              type="button"
              onClick={() => setActiveTab('tests')}
              className={`px-3 py-2.5 text-[13px] font-medium border-b-2 transition-colors ease-lab flex items-center gap-1.5 ${
                activeTab === 'tests'
                  ? 'border-[#1D4ED8] text-[#1D4ED8] font-semibold'
                  : 'border-transparent text-slate-600 hover:text-slate-900'
              }`}
            >
              <CheckCircle2 className="w-3.5 h-3.5" />
              Kết quả kiểm thử
              {result && result.total_tests > 0 && (
                <span className="tabular-nums text-[12px] text-slate-500">
                  ({result.passed_tests}/{result.total_tests})
                </span>
              )}
            </button>
          )}
          <button
            type="button"
            onClick={() => setActiveTab('console')}
            className={`px-3 py-2.5 text-[13px] font-medium border-b-2 transition-colors ease-lab flex items-center gap-1.5 ${
              activeTab === 'console'
                ? 'border-[#1D4ED8] text-[#1D4ED8] font-semibold'
                : 'border-transparent text-slate-600 hover:text-slate-900'
            }`}
          >
            <Terminal className="w-3.5 h-3.5" />
            Console
          </button>
          <button
            type="button"
            onClick={() => setActiveTab('visual')}
            className={`px-3 py-2.5 text-[13px] font-medium border-b-2 transition-colors ease-lab flex items-center gap-1.5 ${
              activeTab === 'visual'
                ? 'border-[#1D4ED8] text-[#1D4ED8] font-semibold'
                : 'border-transparent text-slate-600 hover:text-slate-900'
            }`}
          >
            <BarChart3 className="w-3.5 h-3.5" />
            Trực quan hóa
          </button>
        </div>

        {result && (
          <div className="flex items-center gap-3 text-[13px] tabular-nums">
            <span className="text-slate-500 flex items-center gap-1">
              <Clock className="w-3.5 h-3.5" />
              {result.runtime_ms} ms
            </span>
            {result.xp_earned > 0 && (
              <span className="text-emerald-700 font-semibold">+{result.xp_earned} XP</span>
            )}
          </div>
        )}
      </div>

      {/* Output Content */}
      <div className="p-4 flex-1 min-h-[210px] max-h-[360px] overflow-y-auto bg-white">
        {!result ? (
          <div className="text-[13px] text-slate-500 py-8 text-center">
            Nhấn <span className="text-slate-900 font-semibold">Chạy thử</span> để xem đầu ra hoặc{' '}
            <span className="text-[#1D4ED8] font-semibold">Nộp bài &amp; Chấm tự động</span> để kiểm tra toàn bộ test case.
          </div>
        ) : activeTab === 'tests' && showSubmit ? (
          <div className="space-y-3">
            <div
              className={`flex items-center justify-between p-3 rounded-lg border ${
                result.status === 'passed'
                  ? 'bg-emerald-50 border-emerald-200 text-emerald-900'
                  : 'bg-rose-50 border-rose-200 text-rose-900'
              }`}
            >
              <div className="flex items-center gap-2 font-semibold text-[14px]">
                {result.status === 'passed' ? (
                  <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                ) : (
                  <AlertTriangle className="w-5 h-5 text-rose-600" />
                )}
                {result.status === 'passed'
                  ? 'Xuất sắc! Vượt qua tất cả bài kiểm thử.'
                  : result.status === 'timeout'
                    ? 'Hết thời gian thực thi (Timeout).'
                    : 'Chưa vượt qua toàn bộ kiểm thử.'}
              </div>
              <div className="text-[14px] font-bold tabular-nums">
                Điểm: {result.score.toFixed(0)}/100
              </div>
            </div>

            {result.stderr && (
              <pre className="bg-rose-50 border border-rose-200 text-rose-900 p-3 rounded-lg text-[13px] font-mono overflow-x-auto whitespace-pre-wrap">
                {result.stderr}
              </pre>
            )}

            <div className="divide-y divide-slate-200 border border-slate-200 rounded-lg">
              {result.test_results.map((t, idx) => (
                <div key={idx} className="p-3 text-[13px] flex items-start justify-between gap-3">
                  <div className="flex items-start gap-2.5">
                    {t.passed ? (
                      <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                    ) : (
                      <XCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                    )}
                    <div>
                      <div className="font-semibold text-slate-900 flex items-center gap-1.5">
                        {t.name}
                        {t.is_hidden && (
                          <span className="inline-flex items-center gap-0.5 text-[12px] font-normal text-slate-500">
                            <Lock className="w-3 h-3" /> Test ẩn
                          </span>
                        )}
                      </div>
                      <div className="text-slate-600 mt-0.5">{t.message}</div>
                    </div>
                  </div>
                  <span className="tabular-nums text-slate-500 shrink-0 font-medium">
                    {t.weight} điểm
                  </span>
                </div>
              ))}
            </div>
          </div>
        ) : activeTab === 'console' ? (
          <div className="space-y-3 font-mono text-[13px]">
            {result.stdout ? (
              <div>
                <div className="text-[12px] font-sans font-medium text-slate-500 mb-1">
                  Đầu ra (stdout)
                </div>
                <pre className="bg-[#0E1117] border border-slate-800 rounded-lg p-3.5 text-slate-100 whitespace-pre-wrap overflow-x-auto">
                  {result.stdout}
                </pre>
              </div>
            ) : null}
            {result.stderr ? (
              <div>
                <div className="text-[12px] font-sans font-medium text-rose-600 mb-1">
                  Thông báo lỗi (stderr)
                </div>
                <pre className="bg-rose-50 border border-rose-200 rounded-lg p-3.5 text-rose-900 whitespace-pre-wrap overflow-x-auto">
                  {result.stderr}
                </pre>
              </div>
            ) : null}
            {!result.stdout && !result.stderr && (
              <div className="text-slate-500 py-4 text-center font-sans">
                Mã nguồn thực thi thành công (không có dữ liệu in ra stdout).
              </div>
            )}
          </div>
        ) : (
          <MetricVisualizer metrics={result.metrics || {}} plots={result.plots || []} />
        )}
      </div>
    </div>
  );
}
