import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Download, Play, Table as TableIcon, Upload } from 'lucide-react';
import { apiFetch, TASK_TYPE_LABELS } from '../api';
import { useAuth } from '../AuthContext';
import { DatasetDetail, DatasetSummary } from '../types';

export function DatasetsPage() {
  const { user } = useAuth();
  const [datasets, setDatasets] = useState<DatasetSummary[]>([]);
  const [selectedSlug, setSelectedSlug] = useState<string>('');
  const [detail, setDetail] = useState<DatasetDetail | null>(null);
  const [histCol, setHistCol] = useState<string>('');
  const [showUpload, setShowUpload] = useState(false);

  const [uSlug, setUSlug] = useState('');
  const [uName, setUName] = useState('');
  const [uDesc, setUDesc] = useState('');
  const [uTask, setUTask] = useState('classification');
  const [uTarget, setUTarget] = useState('');
  const [uFile, setUFile] = useState<File | null>(null);
  const [uError, setUError] = useState('');

  const loadList = () => {
    apiFetch<DatasetSummary[]>('/datasets').then((list) => {
      setDatasets(list);
      if (list.length > 0 && !selectedSlug) {
        setSelectedSlug(list[0].slug);
      }
    });
  };

  useEffect(() => {
    loadList();
  }, []);

  useEffect(() => {
    if (!selectedSlug) return;
    apiFetch<DatasetDetail>(`/datasets/${selectedSlug}`).then((d) => {
      setDetail(d);
      if (d.columns.length > 0) {
        setHistCol(d.target_column || d.columns[0].name);
      }
    });
  }, [selectedSlug]);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uFile) return;
    setUError('');
    const form = new FormData();
    form.append('slug', uSlug);
    form.append('name', uName);
    form.append('description', uDesc);
    form.append('task_type', uTask);
    form.append('target_column', uTarget);
    form.append('file', uFile);
    try {
      const created = await apiFetch<{ slug: string }>('/datasets', {
        method: 'POST',
        body: form,
      });
      setShowUpload(false);
      setUSlug('');
      setUName('');
      setUDesc('');
      setUFile(null);
      loadList();
      setSelectedSlug(created.slug);
    } catch (err) {
      setUError(err instanceof Error ? err.message : 'Tải lên thất bại');
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4 pb-5 border-b border-slate-200">
        <div>
          <h1 className="text-[24px] sm:text-[28px] font-bold tracking-[-0.02em] text-slate-950">
            Kho dữ liệu thực hành Học máy
          </h1>
          <p className="text-[14px] text-slate-600 mt-1">
            Xem trước bảng dữ liệu, thống kê mô tả, biểu đồ phân phối và nạp trực tiếp trong Python Sandbox.
          </p>
        </div>
        {user?.role === 'instructor' && (
          <button
            type="button"
            onClick={() => setShowUpload((s) => !s)}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white font-semibold text-[13px] transition-colors ease-lab"
          >
            <Upload className="w-4 h-4" /> Tải lên CSV mới
          </button>
        )}
      </div>

      {showUpload && (
        <form
          onSubmit={handleUpload}
          className="bg-white border border-slate-200 rounded-xl p-5 grid md:grid-cols-2 gap-4"
        >
          <div className="md:col-span-2 text-[15px] font-bold text-slate-950">
            Tải lên bộ dữ liệu CSV mới
          </div>
          {uError && <div className="md:col-span-2 text-[13px] text-rose-700">{uError}</div>}
          <input
            required
            placeholder="Slug (vd: wine_quality)"
            value={uSlug}
            onChange={(e) => setUSlug(e.target.value)}
            className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
          />
          <input
            required
            placeholder="Tên hiển thị"
            value={uName}
            onChange={(e) => setUName(e.target.value)}
            className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
          />
          <select
            value={uTask}
            onChange={(e) => setUTask(e.target.value)}
            className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
          >
            <option value="classification">Phân loại</option>
            <option value="regression">Hồi quy</option>
            <option value="clustering">Phân cụm</option>
          </select>
          <input
            placeholder="Cột mục tiêu (tùy chọn)"
            value={uTarget}
            onChange={(e) => setUTarget(e.target.value)}
            className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
          />
          <input
            required
            placeholder="Mô tả ngắn"
            value={uDesc}
            onChange={(e) => setUDesc(e.target.value)}
            className="md:col-span-2 px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
          />
          <input
            required
            type="file"
            accept=".csv"
            onChange={(e) => setUFile(e.target.files?.[0] || null)}
            className="md:col-span-2 text-[13px] text-slate-700"
          />
          <div className="md:col-span-2 flex gap-2">
            <button
              type="submit"
              className="px-4 py-2 rounded-lg bg-[#1D4ED8] text-white font-semibold text-[13px]"
            >
              Lưu Dataset
            </button>
            <button
              type="button"
              onClick={() => setShowUpload(false)}
              className="px-4 py-2 rounded-lg bg-slate-100 text-slate-700 text-[13px]"
            >
              Hủy
            </button>
          </div>
        </form>
      )}

      <div className="grid lg:grid-cols-12 gap-6 items-start">
        {/* Catalog */}
        <div className="lg:col-span-4 bg-white border border-slate-200 rounded-xl divide-y divide-slate-200 overflow-hidden">
          {datasets.map((d) => (
            <button
              key={d.id}
              type="button"
              onClick={() => setSelectedSlug(d.slug)}
              className={`w-full text-left p-4 transition-colors ease-lab ${
                selectedSlug === d.slug ? 'bg-blue-50/70' : 'bg-white hover:bg-slate-50'
              }`}
            >
              <div className="flex items-center justify-between gap-2 mb-1">
                <span
                  className={`font-bold text-[15px] ${
                    selectedSlug === d.slug ? 'text-[#1D4ED8]' : 'text-slate-950'
                  }`}
                >
                  {d.name}
                </span>
                <span className="text-[12px] text-slate-500">
                  {TASK_TYPE_LABELS[d.task_type] || d.task_type}
                </span>
              </div>
              <p className="text-[13px] text-slate-600 line-clamp-2">{d.description}</p>
              <div className="mt-2 flex items-center justify-between text-[12px] font-mono text-slate-500 tabular-nums">
                <span>{d.slug}</span>
                <span>
                  {d.row_count} dòng × {d.col_count} cột
                </span>
              </div>
            </button>
          ))}
        </div>

        {/* Detail */}
        <div className="lg:col-span-8 space-y-5">
          {detail && (
            <>
              <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-4">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <h2 className="text-[20px] font-bold text-slate-950">{detail.name}</h2>
                    <p className="text-[14px] text-slate-600 mt-1 max-w-[60ch]">
                      {detail.description}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <a
                      href={`/api/datasets/${detail.slug}/download`}
                      className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-slate-50 hover:bg-slate-100 border border-slate-200 text-slate-700 text-[13px] font-medium transition-colors ease-lab"
                    >
                      <Download className="w-3.5 h-3.5" /> Tải CSV
                    </a>
                    <Link
                      to={`/playground?dataset=${detail.slug}`}
                      className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white text-[13px] font-semibold transition-colors ease-lab"
                    >
                      <Play className="w-3.5 h-3.5" /> Mở trong Playground
                    </Link>
                  </div>
                </div>

                <div className="text-[13px] bg-[#0E1117] rounded-lg px-4 py-2.5 font-mono text-slate-100">
                  df = load_dataset("{detail.slug}")
                </div>

                <div>
                  <h3 className="text-[13px] font-semibold text-slate-700 mb-2">
                    Cấu trúc &amp; thống kê mô tả các cột
                  </h3>
                  <div className="overflow-x-auto border border-slate-200 rounded-lg">
                    <table className="w-full text-[13px] text-left tabular-nums">
                      <thead className="bg-slate-50 text-slate-600">
                        <tr>
                          <th className="px-3 py-2 font-semibold">Tên cột</th>
                          <th className="px-3 py-2 font-semibold">Kiểu</th>
                          <th className="px-3 py-2 font-semibold">Min</th>
                          <th className="px-3 py-2 font-semibold">Mean</th>
                          <th className="px-3 py-2 font-semibold">Max</th>
                          <th className="px-3 py-2 font-semibold">Unique</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {detail.columns.map((c) => (
                          <tr key={c.name}>
                            <td className="px-3 py-2 font-mono font-medium text-slate-900">{c.name}</td>
                            <td className="px-3 py-2 font-mono text-slate-500">{c.dtype}</td>
                            <td className="px-3 py-2 font-mono text-slate-700">{c.min ?? '—'}</td>
                            <td className="px-3 py-2 font-mono font-semibold text-[#1D4ED8]">
                              {c.mean ?? '—'}
                            </td>
                            <td className="px-3 py-2 font-mono text-slate-700">{c.max ?? '—'}</td>
                            <td className="px-3 py-2 font-mono text-slate-500">{c.unique}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>

              {detail.histograms[histCol] && (
                <div className="bg-white border border-slate-200 rounded-xl p-6">
                  <div className="flex items-center justify-between gap-3 mb-4">
                    <h3 className="text-[15px] font-bold text-slate-950">Phân phối giá trị theo cột</h3>
                    <select
                      value={histCol}
                      onChange={(e) => setHistCol(e.target.value)}
                      className="px-3 py-1.5 rounded-lg bg-slate-50 border border-slate-300 text-[13px] text-slate-900"
                    >
                      {detail.columns.map((c) => (
                        <option key={c.name} value={c.name}>
                          {c.name}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div className="h-52 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={detail.histograms[histCol]}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                        <XAxis dataKey="bin" stroke="#64748B" fontSize={11} />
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
                        <Bar dataKey="count" name="Số mẫu" fill="#1D4ED8" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              )}

              <div className="bg-white border border-slate-200 rounded-xl p-6">
                <h3 className="text-[15px] font-bold text-slate-950 mb-3 flex items-center gap-1.5">
                  <TableIcon className="w-4 h-4 text-[#1D4ED8]" /> Xem trước 20 dòng đầu tiên
                </h3>
                <div className="overflow-x-auto border border-slate-200 rounded-lg max-h-72">
                  <table className="w-full text-[12px] text-left tabular-nums">
                    <thead className="bg-slate-50 text-slate-700 sticky top-0">
                      <tr>
                        {detail.columns.map((c) => (
                          <th key={c.name} className="px-3 py-2 border-b border-slate-200 whitespace-nowrap font-semibold">
                            {c.name}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {detail.preview.map((row, rIdx) => (
                        <tr key={rIdx} className="hover:bg-slate-50">
                          {detail.columns.map((c) => (
                            <td key={c.name} className="px-3 py-1.5 font-mono text-slate-700 whitespace-nowrap">
                              {String(row[c.name] ?? '')}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
