/**
 * 八字盘结果页 - 四柱+五行+大运+CTA
 * 八字盘动画落定(1.5s)，日主/五行雷达/十神列表；底部 CTA
 */

import { useState, useEffect } from "react";
import { View, Text } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { useStore } from "../../stores";
import BaziPlate from "../../components/BaziPlate";
import WuxingRadar from "../../components/WuxingRadar";
import "./index.scss";

interface BaziResult {
  solar_time: string;
  true_solar_time: string;
  four_pillars: { year: string; month: string; day: string; hour: string };
  day_master: string;
  day_master_element: string;
  wuxing_count: Record<string, number>;
  ten_gods?: Record<string, string>;
  dayun: Array<{ age: number; ganzhi: string; age_range: string }>;
  rules_applied: string[];
}

export default function BaziResult() {
  const [result, setResult] = useState<BaziResult | null>(null);
  const [animating, setAnimating] = useState(true);
  const { birthTime, isMale, baziResult } = useStore();

  useEffect(() => {
    if (baziResult) {
      setResult(baziResult as BaziResult);
      // 动画 1.5s 后落定
      setTimeout(() => setAnimating(false), 1500);
    }
  }, []);

  const goReport = () => {
    Taro.navigateTo({ url: "/pages/floor-upload/index" });
  };

  if (!result)
    return (
      <View className="bazi-result">
        <View className="loading">
          <Text>排盘中...</Text>
        </View>
      </View>
    );

  // 确保五行数据完整（金木水火土）
  const wuxing = {
    金: result.wuxing_count?.金 || 0,
    木: result.wuxing_count?.木 || 0,
    水: result.wuxing_count?.水 || 0,
    火: result.wuxing_count?.火 || 0,
    土: result.wuxing_count?.土 || 0,
  };

  return (
    <View className="bazi-result">
      {/* 八字盘 - 动画落定 */}
      <View className={`plate ${animating ? "plate-animating" : "plate-settled"}`}>
        <View className="plate-header">
          <Text className="plate-title">八字四柱</Text>
          <Text className="plate-subtitle">{result.solar_time}</Text>
        </View>
        <BaziPlate
          fourPillars={result.four_pillars}
          dayMaster={`${result.day_master} (${result.day_master_element})`}
        />
      </View>

      {/* 五行分布 - 雷达图 */}
      <View className="section">
        <Text className="section-title">五行分布</Text>
        <WuxingRadar data={wuxing} size={280} />
        <View className="wuxing-legend">
          {Object.entries(wuxing).map(([name, count]) => (
            <View key={name} className="wx-legend-item">
              <Text className="wx-legend-name">{name}</Text>
              <Text className="wx-legend-count">{count.toFixed(1)}</Text>
            </View>
          ))}
        </View>
      </View>

      {/* 十神列表 */}
      {result.ten_gods && Object.keys(result.ten_gods).length > 0 && (
        <View className="section">
          <Text className="section-title">十神</Text>
          <View className="ten-gods-grid">
            {Object.entries(result.ten_gods).map(([pos, god]) => (
              <View key={pos} className="ten-god-item">
                <Text className="tg-position">{pos}</Text>
                <Text className="tg-name">{god}</Text>
              </View>
            ))}
          </View>
        </View>
      )}

      {/* 大运 */}
      <View className="section">
        <Text className="section-title">大运</Text>
        <View className="dayun-list">
          {result.dayun.slice(0, 8).map((dy, i) => (
            <View key={i} className="dayun-item">
              <Text className="dy-age">{dy.age_range}</Text>
              <Text className="dy-ganzhi">{dy.ganzhi}</Text>
            </View>
          ))}
        </View>
      </View>

      {/* CTA */}
      <View className="cta-btn" onClick={goReport}>
        <Text className="cta-text">完整命理风水报告 ¥29.9</Text>
      </View>
    </View>
  );
}
