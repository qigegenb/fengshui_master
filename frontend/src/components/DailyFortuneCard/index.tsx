/**
 * 首页今日运势卡
 * 四态：无生辰引导 / 骨架加载 / 失败降级 / 成功展示
 * 按日缓存（daily_fortune_cache），同一天零重复请求
 */

import { View, Text } from "@tarojs/components";
import Taro, { useDidShow } from "@tarojs/taro";
import { useState } from "react";
import { api } from "../../services/api";
import type { FortuneDailyResponse } from "../../services/types";
import "./index.scss";

const CACHE_KEY = "daily_fortune_cache";

type CardState = "guide" | "loading" | "error" | "ready";

export default function DailyFortuneCard() {
  const [state, setState] = useState<CardState>("loading");
  const [fortune, setFortune] = useState<FortuneDailyResponse | null>(null);

  useDidShow(() => {
    const birthTime = Taro.getStorageSync("birth_time");
    if (!birthTime) {
      setState("guide");
      return;
    }

    // 命中当日缓存直接用
    const today = new Date().toISOString().slice(0, 10);
    const cache = Taro.getStorageSync(CACHE_KEY) as FortuneDailyResponse | "";
    if (cache && cache.date === today) {
      setFortune(cache);
      setState("ready");
      return;
    }

    loadFortune(birthTime, today);
  });

  const loadFortune = async (birthTime: string, today: string) => {
    setState("loading");
    try {
      const isMale =
        Taro.getStorageSync("is_male") === true ||
        Taro.getStorageSync("is_male") === "true";
      const result = await api.fortuneDaily({
        birth_time: birthTime,
        is_male: isMale,
      });
      Taro.setStorageSync(CACHE_KEY, result);
      setFortune(result);
      setState("ready");
    } catch (err) {
      console.error("今日运势加载失败:", err);
      setState("error");
    }
  };

  const goBaziForm = () => Taro.navigateTo({ url: "/pages/bazi-form/index" });
  const goFortune = () => Taro.navigateTo({ url: "/pages/fortune/index" });

  // 无生辰：引导态
  if (state === "guide") {
    return (
      <View className="dfc dfc-guide" onClick={goBaziForm}>
        <View className="dfc-guide-text">
          <Text className="dfc-guide-title">今日运势</Text>
          <Text className="dfc-guide-desc">输入生辰，解锁你的每日运势</Text>
        </View>
        <Text className="dfc-guide-arrow">›</Text>
      </View>
    );
  }

  // 加载中：骨架条
  if (state === "loading") {
    return (
      <View className="dfc dfc-skeleton">
        <View className="dfc-sk-circle" />
        <View className="dfc-sk-lines">
          <View className="dfc-sk-line" />
          <View className="dfc-sk-line dfc-sk-short" />
        </View>
      </View>
    );
  }

  // 失败：降级入口
  if (state === "error") {
    return (
      <View className="dfc dfc-guide" onClick={goFortune}>
        <View className="dfc-guide-text">
          <Text className="dfc-guide-title">今日运势</Text>
          <Text className="dfc-guide-desc">点击查看今日运势详情</Text>
        </View>
        <Text className="dfc-guide-arrow">›</Text>
      </View>
    );
  }

  if (!fortune) return null;

  const scoreColor =
    fortune.score >= 80
      ? "#ffd700"
      : fortune.score >= 60
      ? "#90ee90"
      : fortune.score >= 40
      ? "#87ceeb"
      : "#ff6b6b";

  return (
    <View className="dfc dfc-ready" onClick={goFortune}>
      <View className="dfc-score-box">
        <Text className="dfc-score" style={{ color: scoreColor }}>
          {fortune.score}
        </Text>
        <Text className="dfc-score-label">今日运势</Text>
      </View>
      <View className="dfc-info">
        <Text className="dfc-ganzhi">{fortune.day_ganzhi}</Text>
        <Text className="dfc-summary">{fortune.summary}</Text>
        <View className="dfc-yiji">
          {fortune.yi?.[0] && (
            <Text className="dfc-yi">宜 {fortune.yi[0]}</Text>
          )}
          {fortune.ji?.[0] && (
            <Text className="dfc-ji">忌 {fortune.ji[0]}</Text>
          )}
        </View>
      </View>
      <Text className="dfc-arrow">›</Text>
    </View>
  );
}
