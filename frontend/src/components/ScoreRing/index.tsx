/**
 * 吉凶指数环组件 - SVG 自绘圆环进度
 */

import { View, Text } from "@tarojs/components";
import "./index.scss";

interface ScoreRingProps {
  score: number;
  size?: number;
  label?: string;
}

function getColor(score: number): string {
  if (score >= 80) return "#10b981"; // 吉 - 绿
  if (score >= 60) return "#f59e0b"; // 平 - 橙
  if (score >= 40) return "#f97316"; // 小凶 - 深橙
  return "#ef4444"; // 凶 - 红
}

function getLabel(score: number): string {
  if (score >= 80) return "吉";
  if (score >= 60) return "平";
  if (score >= 40) return "小凶";
  return "凶";
}

export default function ScoreRing({ score, size = 160, label }: ScoreRingProps) {
  const stroke = size * 0.06;
  const r = (size - stroke * 2) / 2;
  const cx = size / 2;
  const cy = size / 2;
  const circumference = 2 * Math.PI * r;
  const offset = circumference * (1 - score / 100);
  const color = getColor(score);
  const textLabel = label || getLabel(score);

  return (
    <View className="score-ring">
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        {/* 背景环 */}
        <circle
          cx={cx}
          cy={cy}
          r={r}
          fill="none"
          stroke="rgba(255,255,255,0.08)"
          strokeWidth={stroke}
        />
        {/* 进度环 */}
        <circle
          cx={cx}
          cy={cy}
          r={r}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          transform={`rotate(-90 ${cx} ${cy})`}
        />
        {/* 分数文字 */}
        <text
          x={cx}
          y={cy - 6}
          textAnchor="middle"
          dominantBaseline="middle"
          fill={color}
          fontSize={size * 0.28}
          fontWeight="bold"
        >
          {score}
        </text>
        {/* 吉凶标签 */}
        <text
          x={cx}
          y={cy + size * 0.18}
          textAnchor="middle"
          dominantBaseline="middle"
          fill="rgba(255,255,255,0.6)"
          fontSize={size * 0.11}
        >
          {textLabel}
        </text>
      </svg>
    </View>
  );
}
