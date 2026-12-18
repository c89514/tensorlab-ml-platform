import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { BarChart3, Download, Image as ImageIcon } from 'lucide-react';

interface MetricVisualizerProps {
  metrics: Record<string, unknown>;
  plots: string[];
}

const SCALAR_KEYS = ['accuracy', 'precision', 'recall', 'f1', 'r2', 'mse', 'rmse', 'mae', 'loss', 'inertia'];

export function MetricVisualizer({ metrics, plots }: MetricVisualizerProps) {
  const scalarEntries = Object.entries(metrics || {}).filter(
    ([k, v]) => typeof v === 'number' && (SCALAR_KEYS.includes(k) || !Array.isArray(v))
  );

  const lossHistory = Array.isArray(metrics?.loss_history)
    ? (metrics.loss_history as number[]).map((val, idx) => ({ step: idx + 1, loss: val }))
    : null;

  const confusionMatrix = Array.isArray(metrics?.confusion_matrix)
    ? (metrics.confusion_matrix as number[][])
    : null;

  const labels = Array.isArray(metrics?.labels) ? (metrics.labels as string[]) : null;

  const hasContent = scalarEntries.length > 0 || lossHistory || confusionMatrix || plots.length > 0;

  if (!hasContent) {
    return (
      <div className="flex flex-col items-center justify-center py-10 text-center text-slate-500 text-[13px]">
        <BarChart3 className="w-7 h-7 text-slate-300 mb-2" />
        <p>Chưa có biểu đồ hoặc chỉ số nào được ghi nhận.</p>
        <p className="text-slate-400 mt-1">
          Dùng <code className="text-[#1D4ED8] bg-slate-100 px-1.5 py-0.5 rounded">plt.show()</code> hoặc{' '}
          <code className="text-[#1D4ED8] bg-slate-100 px-1.5 py-0.5 rounded">
            log_metrics(&#123;"accuracy": 0.95&#125;)
          </code>{' '}
          để trực quan hóa.
        </p>
      </div>
    );
  }

  let cmMax = 1;
  if (confusionMatrix) {
    cmMax = Math.max(1, ...confusionMatrix.flat());
  }

  return (
    <div className="space-y-5">
      {scalarEntries.length > 0 && (
        <div>
          <h4 className="text-[13px] font-semibold text-slate-700 mb-2">
            Chỉ số đánh giá mô hình
          </h4>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
            {scalarEntries.map(([key, val]) => (
              <div
                key={key}
                className="bg-slate-50 border border-slate-200 rounded-lg px-3 py-2.5"
              >
                <div className="text-[12px] text-slate-500">{key}</div>
                <div className="text-lg font-bold text-[#1D4ED8] tabular-nums mt-0.5">
                  {typeof val === 'number' ? (Number.isInteger(val) ? val : val.toFixed(4)) : String(val)}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {lossHistory && lossHistory.length > 0 && (
        <div className="bg-white border border-slate-200 rounded-lg p-3.5">
          <h4 className="text-[13px] font-semibold text-slate-800 mb-2">
            Đường cong hàm mất mát (Loss History)
          </h4>
          <div className="h-48 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={lossHistory}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="step" stroke="#64748B" fontSize={11} />
                <YAxis stroke="#64748B" fontSize={11} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#FFFFFF',
                    borderColor: '#CBD5E1',
                    borderRadius: '8px',
                    fontSize: '12px',
                    color: '#0F172A',
                  }}
                />
                <Line type="monotone" dataKey="loss" stroke="#1D4ED8" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {confusionMatrix && confusionMatrix.length > 0 && (
        <div className="bg-white border border-slate-200 rounded-lg p-3.5">
          <h4 className="text-[13px] font-semibold text-slate-800 mb-2.5">
            Ma trận nhầm lẫn (Confusion Matrix)
          </h4>
          <div className="overflow-x-auto">
            <table className="border-collapse text-[13px] mx-auto tabular-nums">
              <thead>
                <tr>
                  <th className="p-2 text-slate-500 text-[12px] font-medium">Thực \ Dự đoán</th>
                  {confusionMatrix[0].map((_, cIdx) => (
                    <th key={cIdx} className="p-2 text-slate-800 font-semibold">
                      {labels?.[cIdx] ?? `Lớp ${cIdx}`}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {confusionMatrix.map((row, rIdx) => (
                  <tr key={rIdx}>
                    <td className="p-2 text-slate-800 font-semibold pr-3">
                      {labels?.[rIdx] ?? `Lớp ${rIdx}`}
                    </td>
                    {row.map((cell, cIdx) => {
                      const intensity = Math.max(0.12, cell / cmMax);
                      const isDiag = rIdx === cIdx;
                      return (
                        <td
                          key={cIdx}
                          style={{
                            backgroundColor: isDiag
                              ? `rgba(16, 185, 129, ${intensity * 0.35})`
                              : `rgba(244, 63, 94, ${intensity * 0.25})`,
                          }}
                          className="w-16 h-11 text-center font-semibold text-slate-900 border border-slate-200"
                        >
                          {cell}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {plots.length > 0 && (
        <div className="space-y-3">
          <h4 className="text-[13px] font-semibold text-slate-700 flex items-center gap-1.5">
            <ImageIcon className="w-4 h-4 text-[#1D4ED8]" />
            Biểu đồ Matplotlib ({plots.length})
          </h4>
          <div className="grid grid-cols-1 gap-3">
            {plots.map((b64, idx) => (
              <div key={idx} className="bg-white border border-slate-200 rounded-lg p-3">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[12px] text-slate-500">Biểu đồ #{idx + 1}</span>
                  <a
                    href={`data:image/png;base64,${b64}`}
                    download={`tensorlab-plot-${idx + 1}.png`}
                    className="inline-flex items-center gap-1 text-[12px] font-medium text-[#1D4ED8] hover:text-[#1E40AF]"
                  >
                    <Download className="w-3.5 h-3.5" /> Tải PNG
                  </a>
                </div>
                <img
                  src={`data:image/png;base64,${b64}`}
                  alt={`Biểu đồ ${idx + 1}`}
                  className="rounded max-w-full mx-auto border border-slate-100"
                />
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
