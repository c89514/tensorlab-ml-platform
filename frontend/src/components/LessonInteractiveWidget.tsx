import React, { useMemo, useState } from 'react';
import { SlidersHorizontal, Sparkles } from 'lucide-react';

function GradientDescentLab() {
  const [lr, setLr] = useState(0.25);
  const [steps, setSteps] = useState(10);
  const [startX, setStartX] = useState(-3.5);

  const trajectory = useMemo(() => {
    const pts: { step: number; x: number; loss: number }[] = [];
    let x = startX;
    for (let i = 0; i <= steps; i++) {
      const clampedX = Math.max(-100, Math.min(100, x));
      pts.push({ step: i, x: clampedX, loss: (clampedX - 3.0) ** 2 });
      x = clampedX - lr * 2.0 * (clampedX - 3.0);
    }
    return pts;
  }, [lr, steps, startX]);

  const last = trajectory[trajectory.length - 1];
  const isDiverging = lr > 1.0 || last.loss > 65;
  const isSlow = !isDiverging && last.loss > 1.5;

  const statusBadge = isDiverging
    ? { label: 'Phân kỳ / Vọt đáy', cls: 'bg-rose-50 text-rose-800 border-rose-200' }
    : isSlow
      ? { label: 'Hội tụ chậm', cls: 'bg-amber-50 text-amber-800 border-amber-200' }
      : { label: 'Hội tụ ổn định', cls: 'bg-emerald-50 text-emerald-800 border-emerald-200' };

  const mapX = (x: number) => 44 + ((x + 5) / 16) * 412;
  const mapY = (y: number) => 205 - (Math.min(Math.max(y, 0), 65) / 65) * 180;

  const curvePath = useMemo(() => {
    const d: string[] = [];
    for (let x = -5; x <= 11; x += 0.25) {
      const y = (x - 3.0) ** 2;
      d.push(`${d.length === 0 ? 'M' : 'L'} ${mapX(x).toFixed(1)} ${mapY(y).toFixed(1)}`);
    }
    return d.join(' ');
  }, []);

  const trajPoints = trajectory
    .map((p) => `${mapX(Math.max(-5, Math.min(11, p.x))).toFixed(1)},${mapY(p.loss).toFixed(1)}`)
    .join(' ');

  return (
    <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
      <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-3 bg-slate-50 border-b border-slate-200">
        <div className="flex items-center gap-2">
          <SlidersHorizontal className="w-4 h-4 text-[#1D4ED8]" />
          <span className="text-[14px] font-bold text-slate-950">
            Mô phỏng tương tác: Gradient Descent trên L(θ) = (θ − 3)²
          </span>
        </div>
        <span className={`text-[12px] font-semibold px-2.5 py-0.5 rounded border ${statusBadge.cls}`}>
          {statusBadge.label}
        </span>
      </div>

      <div className="p-5 grid lg:grid-cols-12 gap-5 items-center">
        <div className="lg:col-span-7 border border-slate-200 rounded-lg bg-[#FAFBFD] p-2">
          <svg viewBox="0 0 480 230" className="w-full h-auto">
            <line x1="44" y1="205" x2="456" y2="205" stroke="#CBD5E1" strokeWidth="1.2" />
            <line x1="44" y1="25" x2="44" y2="205" stroke="#CBD5E1" strokeWidth="1.2" />
            <path d={curvePath} fill="none" stroke="#94A3B8" strokeWidth="2.5" />
            <polyline fill="none" stroke="#1D4ED8" strokeWidth="2.2" points={trajPoints} />
            {trajectory.map((p) => (
              <circle
                key={p.step}
                cx={mapX(Math.max(-5, Math.min(11, p.x)))}
                cy={mapY(p.loss)}
                r={p.step === trajectory.length - 1 ? 6 : 3.5}
                fill={p.step === trajectory.length - 1 ? '#E11D48' : '#1D4ED8'}
              />
            ))}
            <circle cx={mapX(3.0)} cy={mapY(0)} r="4.5" fill="#059669" />
            <text x={mapX(3.0)} y="222" textAnchor="middle" fontSize="11" fill="#059669" fontWeight="600">
              θ* = 3.0
            </text>
            <text x="20" y="115" textAnchor="middle" fontSize="11" fill="#64748B" transform="rotate(-90 20 115)">
              Loss L(θ)
            </text>
          </svg>
        </div>

        <div className="lg:col-span-5 space-y-4">
          <div className="space-y-1.5">
            <div className="flex justify-between text-[13px] tabular-nums">
              <span className="font-medium text-slate-700">Tốc độ học (η)</span>
              <span className="font-bold text-[#1D4ED8]">{lr.toFixed(2)}</span>
            </div>
            <input
              type="range"
              min="0.02"
              max="1.10"
              step="0.01"
              value={lr}
              onChange={(e) => setLr(Number(e.target.value))}
              className="w-full accent-[#1D4ED8]"
            />
          </div>

          <div className="space-y-1.5">
            <div className="flex justify-between text-[13px] tabular-nums">
              <span className="font-medium text-slate-700">Số bước lặp</span>
              <span className="font-bold text-slate-900">{steps} bước</span>
            </div>
            <input
              type="range"
              min="1"
              max="15"
              step="1"
              value={steps}
              onChange={(e) => setSteps(Number(e.target.value))}
              className="w-full accent-[#1D4ED8]"
            />
          </div>

          <div className="space-y-1.5">
            <div className="flex justify-between text-[13px] tabular-nums">
              <span className="font-medium text-slate-700">Điểm xuất phát (θ₀)</span>
              <span className="font-bold text-slate-900">{startX.toFixed(1)}</span>
            </div>
            <input
              type="range"
              min="-4.0"
              max="8.0"
              step="0.5"
              value={startX}
              onChange={(e) => setStartX(Number(e.target.value))}
              className="w-full accent-[#1D4ED8]"
            />
          </div>

          <div className="grid grid-cols-2 gap-2.5 pt-2 border-t border-slate-200 tabular-nums text-[13px]">
            <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
              <div className="text-[11px] text-slate-500">θ cuối cùng</div>
              <div className="font-bold text-slate-950">{last.x.toFixed(3)}</div>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
              <div className="text-[11px] text-slate-500">Loss hiện tại</div>
              <div className="font-bold text-[#1D4ED8]">{last.loss.toFixed(4)}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

const HOUSE_SAMPLE: [number, number][] = [
  [36, 3.3], [44, 4.1], [48, 3.8], [52, 4.3], [58, 4.9],
  [65, 5.1], [72, 5.7], [80, 6.4], [88, 6.8], [95, 7.2],
  [104, 8.0], [112, 8.3], [120, 9.0], [128, 9.2], [136, 9.6],
];

function LinearRegressionLab() {
  const [w, setW] = useState(0.03);
  const [b, setB] = useState(3.2);

  const metrics = useMemo(() => {
    const preds = HOUSE_SAMPLE.map(([x]) => w * x + b);
    const ys = HOUSE_SAMPLE.map(([, y]) => y);
    const yMean = ys.reduce((a, c) => a + c, 0) / ys.length;
    const ssRes = ys.reduce((acc, y, i) => acc + (y - preds[i]) ** 2, 0);
    const ssTot = ys.reduce((acc, y) => acc + (y - yMean) ** 2, 0);
    return {
      mse: ssRes / ys.length,
      r2: 1 - ssRes / ssTot,
    };
  }, [w, b]);

  const snapOptimal = () => {
    const n = HOUSE_SAMPLE.length;
    const mx = HOUSE_SAMPLE.reduce((a, [x]) => a + x, 0) / n;
    const my = HOUSE_SAMPLE.reduce((a, [, y]) => a + y, 0) / n;
    const num = HOUSE_SAMPLE.reduce((a, [x, y]) => a + (x - mx) * (y - my), 0);
    const den = HOUSE_SAMPLE.reduce((a, [x]) => a + (x - mx) ** 2, 0);
    const wOpt = num / den;
    const bOpt = my - wOpt * mx;
    setW(Number(wOpt.toFixed(4)));
    setB(Number(bOpt.toFixed(2)));
  };

  const mapX = (x: number) => 46 + ((x - 30) / 112) * 412;
  const mapY = (y: number) => 205 - ((y - 1.5) / 9.5) * 180;

  return (
    <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
      <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-3 bg-slate-50 border-b border-slate-200">
        <div className="flex items-center gap-2">
          <SlidersHorizontal className="w-4 h-4 text-[#1D4ED8]" />
          <span className="text-[14px] font-bold text-slate-950">
            Mô phỏng tương tác: Điều chỉnh đường thẳng y = w·x + b &amp; sai số MSE
          </span>
        </div>
        <button
          type="button"
          onClick={snapOptimal}
          className="inline-flex items-center gap-1.5 px-3 py-1 rounded-md bg-[#1D4ED8] hover:bg-[#1E40AF] text-white text-[12px] font-semibold transition-colors ease-lab"
        >
          <Sparkles className="w-3.5 h-3.5" /> Tìm nghiệm tối ưu (OLS)
        </button>
      </div>

      <div className="p-5 grid lg:grid-cols-12 gap-5 items-center">
        <div className="lg:col-span-7 border border-slate-200 rounded-lg bg-[#FAFBFD] p-2">
          <svg viewBox="0 0 480 230" className="w-full h-auto">
            <line x1="46" y1="205" x2="458" y2="205" stroke="#CBD5E1" strokeWidth="1.2" />
            <line x1="46" y1="25" x2="46" y2="205" stroke="#CBD5E1" strokeWidth="1.2" />
            {HOUSE_SAMPLE.map(([x, y], i) => {
              const yp = w * x + b;
              return (
                <g key={i}>
                  <line
                    x1={mapX(x)}
                    y1={mapY(y)}
                    x2={mapX(x)}
                    y2={mapY(yp)}
                    stroke="#F59E0B"
                    strokeWidth="1.5"
                    strokeDasharray="3 2"
                  />
                  <circle cx={mapX(x)} cy={mapY(y)} r="4" fill="#1D4ED8" />
                </g>
              );
            })}
            <line
              x1={mapX(32)}
              y1={mapY(w * 32 + b)}
              x2={mapX(140)}
              y2={mapY(w * 140 + b)}
              stroke="#E11D48"
              strokeWidth="2.6"
            />
            <text x="250" y="222" textAnchor="middle" fontSize="11" fill="#64748B">
              Diện tích (m²)
            </text>
            <text x="20" y="115" textAnchor="middle" fontSize="11" fill="#64748B" transform="rotate(-90 20 115)">
              Giá (tỷ VNĐ)
            </text>
          </svg>
        </div>

        <div className="lg:col-span-5 space-y-4">
          <div className="space-y-1.5">
            <div className="flex justify-between text-[13px] tabular-nums">
              <span className="font-medium text-slate-700">Trọng số góc (w)</span>
              <span className="font-bold text-[#1D4ED8]">{w.toFixed(4)}</span>
            </div>
            <input
              type="range"
              min="0.00"
              max="0.12"
              step="0.002"
              value={w}
              onChange={(e) => setW(Number(e.target.value))}
              className="w-full accent-[#1D4ED8]"
            />
          </div>

          <div className="space-y-1.5">
            <div className="flex justify-between text-[13px] tabular-nums">
              <span className="font-medium text-slate-700">Độ lệch gốc (b)</span>
              <span className="font-bold text-slate-900">{b.toFixed(2)}</span>
            </div>
            <input
              type="range"
              min="-2.0"
              max="6.0"
              step="0.1"
              value={b}
              onChange={(e) => setB(Number(e.target.value))}
              className="w-full accent-[#1D4ED8]"
            />
          </div>

          <div className="grid grid-cols-2 gap-2.5 pt-2 border-t border-slate-200 tabular-nums text-[13px]">
            <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
              <div className="text-[11px] text-slate-500">Sai số MSE</div>
              <div className="font-bold text-rose-600">{metrics.mse.toFixed(4)}</div>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
              <div className="text-[11px] text-slate-500">Hệ số R²</div>
              <div className="font-bold text-emerald-700">{metrics.r2.toFixed(3)}</div>
            </div>
          </div>
          <p className="text-[12px] text-slate-500">
            Các nét đứt màu vàng biểu diễn phần dư (y − ŷ) mà mô hình cần tối thiểu hóa.
          </p>
        </div>
      </div>
    </div>
  );
}

const EVAL_SAMPLES: { prob: number; actual: 0 | 1 }[] = [
  { prob: 0.08, actual: 0 },
  { prob: 0.16, actual: 0 },
  { prob: 0.24, actual: 0 },
  { prob: 0.35, actual: 1 },
  { prob: 0.42, actual: 0 },
  { prob: 0.54, actual: 1 },
  { prob: 0.61, actual: 0 },
  { prob: 0.72, actual: 1 },
  { prob: 0.84, actual: 1 },
  { prob: 0.93, actual: 1 },
];

function ClassificationThresholdLab() {
  const [threshold, setThreshold] = useState(0.5);

  const cm = useMemo(() => {
    let tp = 0;
    let fp = 0;
    let fn = 0;
    let tn = 0;
    for (const s of EVAL_SAMPLES) {
      const pred = s.prob >= threshold ? 1 : 0;
      if (pred === 1 && s.actual === 1) tp++;
      else if (pred === 1 && s.actual === 0) fp++;
      else if (pred === 0 && s.actual === 1) fn++;
      else tn++;
    }
    const accuracy = (tp + tn) / EVAL_SAMPLES.length;
    const precision = tp + fp > 0 ? tp / (tp + fp) : 0;
    const recall = tp + fn > 0 ? tp / (tp + fn) : 0;
    const f1 = precision + recall > 0 ? (2 * precision * recall) / (precision + recall) : 0;
    return { tp, fp, fn, tn, accuracy, precision, recall, f1 };
  }, [threshold]);

  return (
    <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
      <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-3 bg-slate-50 border-b border-slate-200">
        <div className="flex items-center gap-2">
          <SlidersHorizontal className="w-4 h-4 text-[#1D4ED8]" />
          <span className="text-[14px] font-bold text-slate-950">
            Mô phỏng tương tác: Ngưỡng phân loại (Threshold) &amp; Confusion Matrix
          </span>
        </div>
        <span className="text-[12px] font-bold text-[#1D4ED8] tabular-nums">
          Threshold = {threshold.toFixed(2)}
        </span>
      </div>

      <div className="p-5 space-y-5">
        <div className="space-y-2">
          <div className="flex justify-between text-[13px] text-slate-600 tabular-nums">
            <span>Kéo ngưỡng phân loại từ 0.10 đến 0.90 (mẫu có xác suất ≥ {threshold.toFixed(2)} bị dự đoán là Dương tính)</span>
            <span className="font-semibold text-slate-900">{Math.round(threshold * 100)}%</span>
          </div>
          <input
            type="range"
            min="0.10"
            max="0.90"
            step="0.05"
            value={threshold}
            onChange={(e) => setThreshold(Number(e.target.value))}
            className="w-full accent-[#1D4ED8]"
          />
          {/* Visual Strip */}
          <div className="relative h-12 bg-slate-50 border border-slate-200 rounded-lg px-3 flex items-center">
            <div
              className="absolute top-0 bottom-0 w-0.5 bg-[#1D4ED8] z-10"
              style={{ left: `${threshold * 100}%` }}
            />
            {EVAL_SAMPLES.map((s, idx) => (
              <div
                key={idx}
                title={`p=${s.prob}, nhãn thật=${s.actual}`}
                className={`absolute w-4 h-4 rounded-full border-2 -translate-x-1/2 ${
                  s.actual === 1
                    ? 'bg-emerald-500 border-emerald-800 top-2'
                    : 'bg-slate-400 border-slate-700 bottom-2'
                }`}
                style={{ left: `${s.prob * 100}%` }}
              />
            ))}
          </div>
          <div className="flex justify-between text-[11px] text-slate-500">
            <span>Xác suất dự đoán 0.0 (Hàng dưới: Âm tính thật)</span>
            <span>1.0 (Hàng trên: Dương tính thật)</span>
          </div>
        </div>

        <div className="grid sm:grid-cols-2 gap-4 items-center">
          <div className="grid grid-cols-2 gap-2 text-center text-[13px] tabular-nums">
            <div className="p-2.5 rounded-lg bg-emerald-50 border border-emerald-200">
              <div className="text-[11px] text-emerald-700">TP (Đúng Dương tính)</div>
              <div className="text-[18px] font-bold text-emerald-950">{cm.tp}</div>
            </div>
            <div className="p-2.5 rounded-lg bg-amber-50 border border-amber-200">
              <div className="text-[11px] text-amber-800">FP (Báo động giả)</div>
              <div className="text-[18px] font-bold text-amber-950">{cm.fp}</div>
            </div>
            <div className="p-2.5 rounded-lg bg-rose-50 border border-rose-200">
              <div className="text-[11px] text-rose-700">FN (Bỏ sót Dương tính)</div>
              <div className="text-[18px] font-bold text-rose-950">{cm.fn}</div>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
              <div className="text-[11px] text-slate-600">TN (Đúng Âm tính)</div>
              <div className="text-[18px] font-bold text-slate-950">{cm.tn}</div>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-2 text-[13px] tabular-nums">
            <div className="p-2.5 rounded-lg bg-white border border-slate-200">
              <div className="text-[11px] text-slate-500">Accuracy</div>
              <div className="font-bold text-slate-950">{(cm.accuracy * 100).toFixed(1)}%</div>
            </div>
            <div className="p-2.5 rounded-lg bg-white border border-slate-200">
              <div className="text-[11px] text-slate-500">Precision</div>
              <div className="font-bold text-[#1D4ED8]">{(cm.precision * 100).toFixed(1)}%</div>
            </div>
            <div className="p-2.5 rounded-lg bg-white border border-slate-200">
              <div className="text-[11px] text-slate-500">Recall</div>
              <div className="font-bold text-emerald-700">{(cm.recall * 100).toFixed(1)}%</div>
            </div>
            <div className="p-2.5 rounded-lg bg-blue-50 border border-blue-200">
              <div className="text-[11px] text-[#1D4ED8]">F1-Score</div>
              <div className="font-bold text-[#1D4ED8]">{(cm.f1 * 100).toFixed(1)}%</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export function LessonInteractiveWidget({ lessonSlug }: { lessonSlug: string }) {
  if (lessonSlug === 'gradient-descent-intuition') {
    return <GradientDescentLab />;
  }
  if (lessonSlug === 'linear-regression-normal-equation') {
    return <LinearRegressionLab />;
  }
  if (
    lessonSlug === 'logistic-regression-classification' ||
    lessonSlug === 'data-pipeline-and-evaluation-metrics'
  ) {
    return <ClassificationThresholdLab />;
  }
  return null;
}
