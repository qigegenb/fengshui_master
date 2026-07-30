import { View, Text } from "@tarojs/components";
import Taro, { useLoad, useRouter } from "@tarojs/taro";
import { useState } from "react";
import { api } from "../../services/api";
import type { MarriageTimingResponse } from "../../services/types";
import { useShare } from "../../hooks/useShare";
import TaijiLoader from "../../components/TaijiLoader";
import "./index.scss";

export default function MarriageResult() {
  const router = useRouter();
  const [data, setData] = useState<MarriageTimingResponse | null>(null);
  const [loading, setLoading] = useState(true);

  // 接通转发/朋友圈分享（path 带生辰参数，接收者可直接复看结果）
  useShare(() => {
    const birth = router.params.birth || "";
    const male = router.params.male || "1";
    return {
      title: data
        ? `我的姻缘最佳年份：${(data.best_years || []).slice(0, 2).join("、") || "已揭晓"}`
        : "姻缘时机 · 哪年遇见正缘",
      path: birth
        ? `/pages/marriage-result/index?birth=${birth}&male=${male}`
        : "/pages/marriage-form/index",
    };
  });

  useLoad(() => {
    const birth = decodeURIComponent(router.params.birth || "");
    const male = router.params.male === "1";
    if (birth) loadData(birth, male);
    else setLoading(false);
  });

  const loadData = async (birth: string, male: boolean) => {
    try {
      const result = await api.marriageTiming({ birth_time: birth, is_male: male });
      setData(result);
    } catch (err) {
      console.error(err);
      Taro.showToast({ title: "推演失败，请重试", icon: "none" });
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <View className="marriage-result-page">
        <View className="loading-wrap">
          <TaijiLoader text="姻缘推演中..." subText="结合八字配偶星与流年深度演算" />
        </View>
      </View>
    );
  }

  if (!data) {
    return (
      <View className="marriage-result-page">
        <View className="empty">暂无数据，请返回重新填写生辰</View>
      </View>
    );
  }

  const bestSet = new Set(data.best_years);
  // WXSS 不支持中文类名，等级映射为 ASCII 后缀
  const levelClassMap: Record<string, string> = { 强: "strong", 中: "mid", 弱: "weak" };
  const starMeaning = data.spouse_star === "正财" || data.spouse_star === "偏财"
    ? "男命以财星为妻星"
    : "女命以官星为夫星";

  return (
    <View className="marriage-result-page">
      {/* 配偶星 / 配偶宫 */}
      <View className="star-palace">
        <View className="sp-card">
          <Text className="sp-term">配偶星</Text>
          <Text className="sp-value">{data.spouse_star}</Text>
          <Text className="sp-plain">{starMeaning}</Text>
        </View>
        <View className="sp-card">
          <Text className="sp-term">配偶宫</Text>
          <Text className="sp-value">{data.spouse_palace}</Text>
          <Text className="sp-plain">日支为婚姻宫位</Text>
        </View>
      </View>

      {/* 命局解读（大白话） */}
      <View className="section-card">
        <Text className="card-title">命局姻缘解读</Text>
        <Text className="reading-text">{data.natal_reading}</Text>
      </View>

      {/* 最佳姻缘年 */}
      {data.best_years.length > 0 && (
        <View className="best-card">
          <Text className="card-title">最佳姻缘年</Text>
          <View className="best-years">
            {data.best_years.map((y) => (
              <View className="best-year" key={y}>
                <Text>{y}</Text>
              </View>
            ))}
          </View>
        </View>
      )}

      {/* 逐年预测 */}
      <View className="section-card">
        <Text className="card-title">未来姻缘年份推演</Text>
        {data.yearly_predictions.map((yp) => {
          const isBest = bestSet.has(yp.year);
          const comment = data.year_comments[String(yp.year)];
          return (
            <View className={`year-item ${isBest ? "best" : ""}`} key={yp.year}>
              <View className="year-head">
                <View className="year-left">
                  <Text className="year-num">{yp.year}</Text>
                  <Text className="year-gz">{yp.ganzhi}年 · {yp.age}岁</Text>
                </View>
                <View className={`year-score level-${levelClassMap[yp.level] || "mid"}`}>
                  <Text>{yp.score}分 · {yp.level}</Text>
                </View>
              </View>
              {yp.signals.length > 0 && (
                <View className="signals">
                  {yp.signals.map((s, i) => (
                    <Text className="signal-tag" key={i}>{s}</Text>
                  ))}
                </View>
              )}
              {comment && <Text className="year-comment">{comment}</Text>}
            </View>
          );
        })}
      </View>

      {/* 总结 */}
      <View className="section-card">
        <Text className="card-title">姻缘总结</Text>
        <Text className="reading-text">{data.summary}</Text>
      </View>

      {/* 建议 */}
      <View className="section-card">
        <Text className="card-title">开运建议</Text>
        {data.advice.map((a, i) => (
          <Text className="advice-item" key={i}>• {a}</Text>
        ))}
      </View>

      {/* 免责声明 + 典籍依据 */}
      <View className="disclaimer">
        <Text className="disclaimer-text">
          本结果基于传统命理文化推演，仅供娱乐参考，不构成任何婚期承诺。婚姻幸福在于双方用心经营，请理性看待。
        </Text>
        <Text className="classic">分析依据：《三命通会》《渊海子平》《滴天髓》</Text>
      </View>
    </View>
  );
}
