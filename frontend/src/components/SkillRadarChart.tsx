import {
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from 'recharts';
import { SkillMastery } from '../types';

export function SkillRadarChart({ data }: { data: SkillMastery[] }) {
  return (
    <div className="w-full h-76">
      <ResponsiveContainer width="100%" height="100%">
        <RadarChart cx="50%" cy="50%" outerRadius="68%" data={data}>
          <PolarGrid stroke="#CBD5E1" />
          <PolarAngleAxis dataKey="label" tick={{ fill: '#334155', fontSize: 11 }} />
          <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fill: '#64748B', fontSize: 10 }} />
          <Radar
            name="Mức thành thạo (%)"
            dataKey="mastery"
            stroke="#1D4ED8"
            fill="#1D4ED8"
            fillOpacity={0.18}
            strokeWidth={2}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: '#FFFFFF',
              borderColor: '#CBD5E1',
              borderRadius: '8px',
              color: '#0F172A',
              fontSize: '13px',
              boxShadow: '0 4px 12px rgba(15, 23, 42, 0.08)',
            }}
            formatter={(val: number) => [`${val}%`, 'Thành thạo']}
          />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
