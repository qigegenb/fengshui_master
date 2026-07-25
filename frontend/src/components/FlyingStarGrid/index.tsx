/**
 * 九宫飞星图组件 - SVG 自绘 3×3 九宫格
 */

import { View, Text } from "@tarojs/components";
import "./index.scss";

interface FlyingStarGridProps {
  grid: string[][]; // 3×3 二维数组，每格飞星数字
  period?: number;
}

const STAR_NAMES: Record<string, string> = {
  "1": "一白",
  "2": "二黑",
  "3": "三碧",
  "4": "四绿",
  "5": "五黄",
  "6": "六白",
  "7": "七赤",
  "8": "八白",
  "9": "九紫",
};

const STAR_COLORS: Record<string, string> = {
  "1": "#3b82f6",
  "2": "#6b7280",
  "3": "#10b981",
  "4": "#84cc16",
  "5": "#dc2626",
  "6": "#e5e7eb",
  "7": "#ef4444",
  "8": "#f59e0b",
  "9": "#a855f7",
};

export default function FlyingStarGrid({ grid, period }: FlyingStarGridProps) {
  return (
    <View className="flying-star-grid">
      {period && (
        <View className="grid-header">
          <Text>{period}运飞星盘</Text>
        </View>
      )}
      <View className="grid-3x3">
        {grid.map((row, ri) =>
          row.map((star, ci) => (
            <View
              key={`${ri}-${ci}`}
              className="grid-cell"
              style={{ borderColor: STAR_COLORS[star] || "var(--color-border)" }}
            >
              <Text
                className="star-num"
                style={{ color: STAR_COLORS[star] || "var(--color-text)" }}
              >
                {star}
              </Text>
              <Text className="star-name">{STAR_NAMES[star] || star}</Text>
            </View>
          ))
        )}
      </View>
    </View>
  );
}
