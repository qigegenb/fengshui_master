import { View, Text } from "@tarojs/components";
import Taro, { useLoad } from "@tarojs/taro";
import { useState } from "react";
import { api } from "../../services/api";
import type { FortuneAnnualResponse } from "../../services/types";
import { useShare } from "../../hooks/useShare";
import TaijiLoader from "../../components/TaijiLoader";
import "./index.scss";

export default function FortuneAnnual() {
  const [data, setData] = useState<FortuneAnnualResponse | null>(null);
  const [loading, setLoading] = useState(true);

  // 接通转发/朋友圈分享
  useShare(() => ({
    title: data
      ? `${data.year}流年运势${data.year_score}分 · ${data.base_tone}`
      : "流年运势 · 看你今年运势走势",
    path: "/pages/fortune-annual/index",
  }));

  useLoad(() => { loadData(); });

  const loadData = async () => {
    try {
      const birthTime = Taro.getStorageSync("birth_time") || "1990-01-01 12:00";
      const isMale = Taro.getStorageSync("is_male") !== false;
      const result = await api.fortuneAnnual({ birth_time: birthTime, is_male: isMale });
      setData(result);
    } catch (err) {
      Taro.showToast({ title: "加载失败", icon: "none" });
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <View className="annual-page"><View className="loading loading-taiji"><TaijiLoader text="流年推演中..." /></View></View>;
  if (!data) return <View className="annual-page"><View className="loading">暂无数据</View></View>;

  return (
    <View className="annual-page">
      <View className="header-card">
        <Text className="year-title">{data.year}年运势</Text>
        <Text className="ganzhi">{data.liunian_ganzhi}年</Text>
        <Text className="score">{data.year_score}</Text>
        <Text className="tone">{data.base_tone}</Text>
        <View className="keywords">
          {data.keywords.map((kw, i) => <Text className="keyword" key={i}>{kw}</Text>)}
        </View>
      </View>

      <View className="monthly-card">
        <Text className="card-title">月度运势</Text>
        {data.monthly_scores.map((m) => (
          <View className="month-item" key={m.month}>
            <Text className="month-name">{m.month_name}</Text>
            <View className="month-bar"><View className="fill" style={{ width: `${m.score}%` }} /></View>
            <Text className="month-score">{m.score}</Text>
          </View>
        ))}
      </View>

      {data.warnings.length > 0 && (
        <View className="warning-card">
          <Text className="card-title">注意事项</Text>
          {data.warnings.map((w, i) => <Text className="warning-item" key={i}>{w.description}</Text>)}
        </View>
      )}

      <View className="remedy-card">
        <Text className="card-title">化解建议</Text>
        {data.remedies.map((r, i) => <Text className="remedy-item" key={i}>{r}</Text>)}
      </View>
    </View>
  );
}
