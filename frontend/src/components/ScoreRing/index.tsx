/**
 * 吉凶指数环组件 - 纯 CSS conic-gradient 圆环 (微信小程序不支持 SVG)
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
  const color = getColor(score);
  const textLabel = label || getLabel(score);
  const deg = Math.round((score / 100) * 360);
  const ringWidth = Math.round(size * 0.09);

  return (
    <View
      className="score-ring"
      style={{
        width: `${size}px`,
        height: `${size}px`,
        background: `conic-gradient(${color} 0deg ${deg}deg, rgba(255,255,255,0.08) ${deg}deg 360deg)`,
      }}
    >
      <View
        className="score-ring-inner"
        style={{
          width: `${size - ringWidth * 2}px`,
          height: `${size - ringWidth * 2}px`,
        }}
      >
        <Text className="score-ring-num" style={{ color, fontSize: `${size * 0.3}px` }}>
          {score}
        </Text>
        <Text className="score-ring-label">{textLabel}</Text>
      </View>
    </View>
  );
}
