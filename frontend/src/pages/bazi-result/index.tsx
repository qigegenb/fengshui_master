/**
 * 八字排盘结果页 - 纯免费
 * 顶部: 白话解读（性格/五行/开运建议）
 * 下方: 专业排盘（四柱/五行/十神/大运）
 */

import { useState, useEffect } from "react";
import { View, Text } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { useStore } from "../../stores";
import { useShare } from "../../hooks/useShare";
import BaziPlate from "../../components/BaziPlate";
import WuxingRadar from "../../components/WuxingRadar";
import { buildReading, ELEMENT_LUCK } from "../../utils/baziReading";
import "./index.scss";

interface TenGodItem {
  gan: string;
  ten_god: string;
}

interface BaziResult {
  solar_time: string;
  true_solar_time: string;
  four_pillars: { year: string; month: string; day: string; hour: string };
  day_master: string;
  day_master_element: string;
  day_master_name?: string;
  strength?: string;
  favorable_elements?: string[];
  wuxing_count: Record<string, number>;
  ten_gods?: Record<string, string | TenGodItem[]>;
  dayun: Array<{ age: number; ganzhi: string; age_range: string }>;
  rules_applied: string[];
}

const POS_LABEL: Record<string, string> = {
  year_gan: "年干",
  year_zhi_cang: "年支藏干",
  month_gan: "月干",
  month_zhi_cang: "月支藏干",
  day_gan: "日干",
  day_zhi_cang: "日支藏干",
  hour_gan: "时干",
  hour_zhi_cang: "时支藏干",
};

function renderTenGodValue(value: string | TenGodItem[]): string {
  if (typeof value === "string") return value;
  if (Array.isArray(value)) {
    return value.map((item) => `${item.gan}(${item.ten_god})`).join(" / ");
  }
  return "";
}

export default function BaziResult() {
  const [result, setResult] = useState<BaziResult | null>(null);
  const [animating, setAnimating] = useState(true);
  const [showPro, setShowPro] = useState(true);
  const { baziResult } = useStore();

  // 接通转发/朋友圈分享
  useShare(() => ({
    title: result
      ? `我的命盘：${result.day_master}${result.day_master_element}命${result.strength ? ` · 日主${result.strength}` : ""}`
      : "八字排盘：3分钟看懂性格与运势",
    path: "/pages/bazi-form/index",
  }));

  useEffect(() => {
    if (baziResult) {
      setResult(baziResult as BaziResult);
      setTimeout(() => setAnimating(false), 1500);
    }
  }, []);

  // 无数据（如分享接收者直接打开）：引导去排盘，避免卡在"排盘中"
  if (!result)
    return (
      <View className="bazi-result">
        <View className="loading">
          <Text>还没有命盘数据</Text>
          <View
            className="empty-cta"
            onClick={() => Taro.redirectTo({ url: "/pages/bazi-form/index" })}
          >
            <Text>立即免费排盘</Text>
          </View>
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

  const reading = buildReading(
    result.day_master,
    result.day_master_element,
    result.strength || "",
    wuxing,
    result.favorable_elements || []
  );

  return (
    <View className="bazi-result">
      {/* ===== 白话解读 ===== */}
      <View className={`reading ${animating ? "plate-animating" : "plate-settled"}`}>
        <View className="reading-header">
          <Text className="reading-title">你的命格解读</Text>
          <Text className="reading-sub">
            {result.day_master_name || `${result.day_master}${result.day_master_element}`} ·{" "}
            {result.strength || "中和"}
          </Text>
        </View>

        {/* 性格 */}
        <View className="reading-block">
          <Text className="reading-label">性格底色</Text>
          <Text className="reading-text">{reading.personality}。</Text>
          <Text className="reading-text sub">{reading.strengthNote}。</Text>
        </View>

        {/* 五行偏旺偏弱 */}
        <View className="reading-block">
          <Text className="reading-label">五行格局</Text>
          {reading.strongest.text && (
            <Text className="reading-text">{reading.strongest.text}。</Text>
          )}
          {reading.weakest.text && (
            <Text className="reading-text sub">{reading.weakest.text}。</Text>
          )}
        </View>

        {/* 开运建议 */}
        {reading.favorable.length > 0 && (
          <View className="reading-block">
            <Text className="reading-label">开运建议（喜用五行）</Text>
            <View className="luck-grid">
              {reading.favorable.map((el) => {
                const luck = ELEMENT_LUCK[el];
                if (!luck) return null;
                return (
                  <View key={el} className="luck-item">
                    <Text className="luck-element">喜「{el}」</Text>
                    <Text className="luck-line">幸运色：{luck.color}</Text>
                    <Text className="luck-line">利方位：{luck.direction}</Text>
                    <Text className="luck-line">幸运数：{luck.number}</Text>
                    <Text className="luck-line">宜从事：{luck.industry}</Text>
                  </View>
                );
              })}
            </View>
          </View>
        )}
      </View>

      {/* ===== 专业排盘（折叠） ===== */}
      <View className="pro-toggle" onClick={() => setShowPro(!showPro)}>
        <Text className="pro-toggle-text">
          {showPro ? "收起专业排盘 ▲" : "查看专业排盘 ▼"}
        </Text>
      </View>

      {showPro && (
        <View className="pro-section">
          {/* 八字盘 */}
          <View className="plate">
            <View className="plate-header">
              <Text className="plate-title">八字四柱</Text>
              <Text className="plate-subtitle">{result.solar_time}</Text>
            </View>
            <BaziPlate
              fourPillars={result.four_pillars}
              dayMaster={`${result.day_master} (${result.day_master_element})`}
            />
          </View>

          {/* 五行分布 */}
          <View className="section">
            <Text className="section-title">五行分布</Text>
            <WuxingRadar data={wuxing} size={280} />
          </View>

          {/* 十神列表 */}
          {result.ten_gods && Object.keys(result.ten_gods).length > 0 && (
            <View className="section">
              <Text className="section-title">十神</Text>
              <View className="ten-gods-grid">
                {Object.entries(result.ten_gods).map(([pos, god]) => (
                  <View key={pos} className="ten-god-item">
                    <Text className="tg-position">{POS_LABEL[pos] || pos}</Text>
                    <Text className="tg-name">{renderTenGodValue(god)}</Text>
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
        </View>
      )}

      {/* 免费提示 */}
      <View className="free-note">
        <Text className="free-note-text">本命理解读完全免费 · 仅供传统文化参考</Text>
      </View>
    </View>
  );
}
