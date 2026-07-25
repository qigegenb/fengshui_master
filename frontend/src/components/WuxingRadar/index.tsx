/**
 * 五行分布组件 - 纯 CSS 横向条形图 (微信小程序不支持 SVG)
 */

import { View, Text } from "@tarojs/components";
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

const WUXING_META: Array<{ key: keyof WuxingRadarProps["data"]; color: string }> = [
  { key: "金", color: "#d4a055" },
  { key: "木", color: "#4a9d5f" },
  { key: "水", color: "#4a7fb5" },
  { key: "火", color: "#c44d4d" },
  { key: "土", color: "#a07845" },
];

export default function WuxingRadar({ data }: WuxingRadarProps) {
  const max = Math.max(...Object.values(data), 1);

  return (
    <View className="wuxing-radar">
      {WUXING_META.map(({ key, color }) => {
        const value = data[key] || 0;
        const percent = Math.max(4, Math.round((value / max) * 100));
        return (
          <View key={key} className="wx-bar-row">
            <Text className="wx-bar-label">{key}</Text>
            <View className="wx-bar-track">
              <View
                className="wx-bar-fill"
                style={{ width: `${percent}%`, backgroundColor: color }}
              />
            </View>
            <Text className="wx-bar-value">{value.toFixed(1)}</Text>
          </View>
        );
      })}
    </View>
  );
}
