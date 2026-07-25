/**
 * 五行雷达图组件 - SVG 自绘五角雷达
 */

import { View } from "@tarojs/components";
import "./index.scss";

interface WuxingRadarProps {
  data: {
    金: number;
    木: number;
    水: number;
    火: number;
    土: number;
  };
  size?: number;
}

const WUXING_LABELS: Array<{ key: keyof WuxingRadarProps["data"]; label: string }> = [
  { key: "金", label: "金" },
  { key: "木", label: "木" },
  { key: "水", label: "水" },
  { key: "火", label: "火" },
  { key: "土", label: "土" },
];

export default function WuxingRadar({ data, size = 240 }: WuxingRadarProps) {
  const max = Math.max(...Object.values(data), 1);
  const cx = size / 2;
  const cy = size / 2;
  const r = size * 0.35;

  // 5 个顶点角度（从顶部开始顺时针）
  const angles = WUXING_LABELS.map((_, i) => (Math.PI * 2 * i) / 5 - Math.PI / 2);

  // 数据点坐标
  const points = angles.map((angle, i) => {
    const val = data[WUXING_LABELS[i].key] || 0;
    const dist = (val / max) * r;
    return {
      x: cx + Math.cos(angle) * dist,
      y: cy + Math.sin(angle) * dist,
      labelX: cx + Math.cos(angle) * (r + 20),
      labelY: cy + Math.sin(angle) * (r + 20),
      label: WUXING_LABELS[i].label,
      value: val,
    };
  });

  // 雷达多边形 points
  const polygonPoints = points.map((p) => `${p.x},${p.y}`).join(" ");

  // 网格圈（3层）
  const gridRings = [0.33, 0.66, 1].map((scale) =>
    angles
      .map((angle) => {
        const x = cx + Math.cos(angle) * r * scale;
        const y = cy + Math.sin(angle) * r * scale;
        return `${x},${y}`;
      })
      .join(" ")
  );

  // 轴线
  const axes = angles.map((angle) => {
    const x = cx + Math.cos(angle) * r;
    const y = cy + Math.sin(angle) * r;
    return { x1: cx, y1: cy, x2: x, y2: y };
  });

  return (
    <View className="wuxing-radar">
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        {/* 网格 */}
        {gridRings.map((pts, i) => (
          <polygon
            key={i}
            points={pts}
            fill="none"
            stroke="rgba(255,255,255,0.1)"
            strokeWidth="1"
          />
        ))}
        {/* 轴线 */}
        {axes.map((axis, i) => (
          <line
            key={i}
            x1={axis.x1}
            y1={axis.y1}
            x2={axis.x2}
            y2={axis.y2}
            stroke="rgba(255,255,255,0.08)"
            strokeWidth="1"
          />
        ))}
        {/* 数据多边形 */}
        <polygon
          points={polygonPoints}
          fill="rgba(197,160,71,0.25)"
          stroke="rgb(197,160,71)"
          strokeWidth="2"
        />
        {/* 数据点 */}
        {points.map((p, i) => (
          <circle key={i} cx={p.x} cy={p.y} r="4" fill="rgb(197,160,71)" />
        ))}
        {/* 标签 */}
        {points.map((p, i) => (
          <text
            key={i}
            x={p.labelX}
            y={p.labelY}
            textAnchor="middle"
            dominantBaseline="middle"
            fill="rgba(255,255,255,0.7)"
            fontSize="14"
          >
            {p.label}{p.value}
          </text>
        ))}
      </svg>
    </View>
  );
}
