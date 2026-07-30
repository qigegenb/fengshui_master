import { View, Text } from "@tarojs/components";
import Taro, { useLoad, useRouter } from "@tarojs/taro";
import { useState } from "react";
import { api } from "../../services/api";
import type { CompatibilityResponse } from "../../services/types";
import { useShare } from "../../hooks/useShare";
import TaijiLoader from "../../components/TaijiLoader";
import "./index.scss";

export default function CompatibilityResult() {
  const router = useRouter();
  const [data, setData] = useState<CompatibilityResponse | null>(null);
  const [loading, setLoading] = useState(true);

  // 接通转发/朋友圈分享（path 带双方生辰参数，接收者可直接复看结果）
  useShare(() => {
    const male = router.params.male || "";
    const female = router.params.female || "";
    return {
      title: data
        ? `八字合婚${data.total_score}分！测测你和TA的缘分`
        : "八字合婚 · 测测你们的缘分指数",
      path: male && female
        ? `/pages/compatibility-result/index?male=${male}&female=${female}`
        : "/pages/compatibility-form/index",
    };
  });

  useLoad(() => {
    const male = decodeURIComponent(router.params.male || "");
    const female = decodeURIComponent(router.params.female || "");
    if (male && female) loadData(male, female);
    else setLoading(false);
  });

  const loadData = async (male: string, female: string) => {
    try {
      const result = await api.compatibility({ male_birth_time: male, female_birth_time: female });
      setData(result);
    } catch (err) {
      Taro.showToast({ title: "加载失败", icon: "none" });
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <View className="compat-result-page"><View className="loading loading-taiji"><TaijiLoader text="合婚推演中..." /></View></View>;
  if (!data) return <View className="compat-result-page"><View className="loading">暂无数据</View></View>;

  return (
    <View className="compat-result-page">
      <View className="score-card">
        <Text className="score">{data.total_score}</Text>
        <Text className="summary">{data.summary}</Text>
      </View>

      <View className="dim-card">
        <Text className="card-title">详细分析</Text>
        {data.dimensions.map((dim, i) => (
          <View className="dim-item" key={i}>
            <View className="dim-header">
              <Text className="dim-name">{dim.name}</Text>
              <Text className="dim-score">{dim.score}分</Text>
            </View>
            <Text className="dim-detail">{dim.detail}</Text>
          </View>
        ))}
      </View>

      <View className="advice-card">
        <Text className="card-title">建议</Text>
        {data.advice.map((a, i) => <Text className="advice-item" key={i}>• {a}</Text>)}
      </View>
    </View>
  );
}
