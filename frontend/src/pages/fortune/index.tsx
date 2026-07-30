import { View, Text } from "@tarojs/components";
import Taro, { useLoad } from "@tarojs/taro";
import { useState } from "react";
import { api } from "../../services/api";
import type { FortuneDailyResponse } from "../../services/types";
import { useShare } from "../../hooks/useShare";
import SharePoster from "../../components/SharePoster";
import TaijiLoader from "../../components/TaijiLoader";
import "./index.scss";

export default function Fortune() {
  const [fortune, setFortune] = useState<FortuneDailyResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [showPoster, setShowPoster] = useState(false);

  // 接通转发/朋友圈分享
  useShare(() => ({
    title: fortune
      ? `今日运势${fortune.score}分 · ${fortune.day_ganzhi}，快来测测你的`
      : "今日运势 · 每日宜忌速查",
    path: "/pages/fortune/index",
  }));

  useLoad(() => {
    loadFortune();
  });

  const loadFortune = async () => {
    try {
      // 从全局状态或缓存获取用户八字信息
      const birthTime = Taro.getStorageSync("birth_time") || "1990-01-01 12:00";
      const isMale = Taro.getStorageSync("is_male") !== false;

      const result = await api.fortuneDaily({
        birth_time: birthTime,
        is_male: isMale,
      });
      setFortune(result);
    } catch (err) {
      console.error("Failed to load fortune:", err);
      Taro.showToast({ title: "加载失败", icon: "none" });
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 80) return "#ffd700";
    if (score >= 60) return "#90ee90";
    if (score >= 40) return "#87ceeb";
    return "#ff6b6b";
  };

  const dimensions = [
    { key: "career", label: "事业" },
    { key: "wealth", label: "财运" },
    { key: "love", label: "感情" },
    { key: "health", label: "健康" },
  ];

  if (loading) {
    return (
      <View className="fortune-page">
        <View className="loading loading-taiji">
          <TaijiLoader text="运势推演中..." />
        </View>
      </View>
    );
  }

  if (!fortune) {
    return (
      <View className="fortune-page">
        <View className="loading">暂无数据</View>
      </View>
    );
  }

  return (
    <View className="fortune-page">
      {/* 评分卡片 */}
      <View className="score-card">
        <Text className="date-info">
          {fortune.date} {fortune.day_ganzhi}
        </Text>
        <View
          className="score-ring"
          style={{ "--score-percent": `${fortune.score}%` } as React.CSSProperties}
        >
          <View className="score-inner">
            <Text className="score-value" style={{ color: getScoreColor(fortune.score) }}>
              {fortune.score}
            </Text>
            <Text className="score-label">综合运势</Text>
          </View>
        </View>
        <Text className="summary">{fortune.summary}</Text>
      </View>

      {/* 四维评分 */}
      <View className="dimensions-card">
        <Text className="card-title">运势详情</Text>
        {dimensions.map((dim) => (
          <View className="dimension-item" key={dim.key}>
            <Text className="dim-label">{dim.label}</Text>
            <View className="dim-bar">
              <View
                className="dim-fill"
                style={{ width: `${fortune.dimensions[dim.key]}%` }}
              />
            </View>
            <Text className="dim-score">{fortune.dimensions[dim.key]}</Text>
          </View>
        ))}
      </View>

      {/* 宜忌 */}
      <View className="yiji-card">
        <Text className="card-title">今日宜忌</Text>
        <View className="yi-section">
          <Text className="section-label yi">宜</Text>
          <View className="tags">
            {fortune.yi.map((item, idx) => (
              <Text className="tag yi-tag" key={idx}>
                {item}
              </Text>
            ))}
          </View>
        </View>
        <View className="ji-section">
          <Text className="section-label ji">忌</Text>
          <View className="tags">
            {fortune.ji.map((item, idx) => (
              <Text className="tag ji-tag" key={idx}>
                {item}
              </Text>
            ))}
          </View>
        </View>
      </View>

      {/* 幸运信息 */}
      <View className="lucky-card">
        <Text className="card-title">幸运指南</Text>
        <View className="lucky-items">
          <View className="lucky-item">
            <Text className="lucky-value">{fortune.lucky_color}</Text>
            <Text className="lucky-label">幸运色</Text>
          </View>
          <View className="lucky-item">
            <Text className="lucky-value">{fortune.lucky_number}</Text>
            <Text className="lucky-label">幸运数字</Text>
          </View>
          <View className="lucky-item">
            <Text className="lucky-value">{fortune.nobleman_direction}</Text>
            <Text className="lucky-label">贵人方位</Text>
          </View>
        </View>
      </View>

      {/* 分享海报 */}
      <View className="poster-btn" onClick={() => setShowPoster(true)}>
        <Text>生成运势海报 · 分享给好友</Text>
      </View>

      <SharePoster
        visible={showPoster}
        title="今日运势"
        subtitle={`${fortune.date} · ${fortune.day_ganzhi}`}
        score={fortune.score}
        scoreLabel="今日运势评分"
        keywords={[
          ...(fortune.yi?.[0] ? [`宜 ${fortune.yi[0]}`] : []),
          ...(fortune.ji?.[0] ? [`忌 ${fortune.ji[0]}`] : []),
          `幸运色 ${fortune.lucky_color}`,
          `贵人方位 ${fortune.nobleman_direction}`,
        ]}
        comment={fortune.summary}
        onClose={() => setShowPoster(false)}
      />
    </View>
  );
}
