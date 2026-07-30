import { View, Text } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { useState, useEffect } from "react";
import { api } from "../../services/api";
import type { DetailedReportResponse } from "../../services/types";
import { useShare } from "../../hooks/useShare";
import SharePoster from "../../components/SharePoster";
import TaijiLoader from "../../components/TaijiLoader";
import "./index.scss";

export default function ReportDetailed() {
  const [report, setReport] = useState<DetailedReportResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [showShareCard, setShowShareCard] = useState(false);
  const [cardData, setCardData] = useState<Record<string, unknown> | null>(null);

  // 接通转发/朋友圈分享
  useShare(() => {
    const liunian = (report?.liunian_analysis || {}) as Record<string, unknown>;
    return {
      title: report
        ? `${liunian.year || new Date().getFullYear()}年度详批：综合评分${liunian.year_score ?? ""}分`
        : "年度详批 · AI 命理深度报告",
      path: "/pages/report-detailed/index",
    };
  });

  useEffect(() => {
    loadReport();
  }, []);

  const loadReport = async () => {
    try {
      const birthTime = Taro.getStorageSync("birth_time");
      const isMale = Taro.getStorageSync("is_male") === true
        || Taro.getStorageSync("is_male") === "true";
      if (!birthTime) {
        Taro.showToast({ title: "请先完成八字排盘", icon: "none" });
        setLoading(false);
        return;
      }
      const res = await api.detailedReport({
        birth_time: birthTime,
        is_male: isMale,
        target_year: new Date().getFullYear(),
        openid: Taro.getStorageSync("openid") || "",
      });
      setReport(res);
    } catch {
      Taro.showToast({ title: "报告生成失败", icon: "none" });
    } finally {
      setLoading(false);
    }
  };

  // 生成分享卡片数据
  const generateShareCard = async () => {
    if (!report) return;
    try {
      const geju = report.geju as Record<string, unknown>;
      const liunian = report.liunian_analysis as Record<string, unknown>;
      
      // 生成四维运势描述（从格局描述中提取）
      const dimDesc: Record<string, string> = {
        career: String(geju.career || "稳中求进"),
        wealth: String(geju.wealth || "正财平稳"),
        love: String(geju.marriage || "和谐稳定"),
        health: String(geju.health || "注意养生"),
      };

      const res = await api.generateCard({
        card_type: "nianduxiangpi",
        data: {
          year_score: liunian.year_score,
          ge_name: geju.ge_name,
          ge_level: geju.ge_level,
          yongshen: (report.yongshen as Record<string, unknown>).yong_shen,
          year: liunian.year,
          liunian_ganzhi: liunian.liunian_ganzhi,
          base_tone: liunian.base_tone,
          keywords: liunian.keywords,
          dimensions: dimDesc,
          summary: report.summary,
        },
        style: "shuimo",
      });
      setCardData(res);
      setShowShareCard(true);
    } catch {
      Taro.showToast({ title: "卡片生成失败", icon: "none" });
    }
  };

  if (loading) {
    return (
      <View className="report-page">
        <View className="loading-box">
          <TaijiLoader text="年度详批生成中..." subText="AI 深度分析，请稍候" />
        </View>
      </View>
    );
  }

  if (!report) {
    return (
      <View className="report-page">
        <View className="empty-box">
          <Text className="empty-text">暂无报告数据</Text>
        </View>
      </View>
    );
  }

  const geju = report.geju as Record<string, unknown>;
  const yongshen = report.yongshen as Record<string, unknown>;
  const liunian = report.liunian_analysis as Record<string, unknown>;
  const monthlyDetail = (liunian.monthly_detail || []) as Array<Record<string, unknown>>;
  const taisui = (liunian.taisui || {}) as Record<string, unknown>;
  const taisuiRemedies = (liunian.taisui_remedies || []) as string[];
  const luckyElements = (liunian.lucky_elements || {}) as Record<string, unknown>;
  const decadeTrend = (liunian.decade_trend || []) as Array<Record<string, unknown>>;

  return (
    <View className="report-page">
      {/* 分享按钮 */}
      <View className="share-btn-box">
        <View className="share-btn" onClick={generateShareCard}>
          <Text className="share-btn-text">生成分享卡片</Text>
        </View>
      </View>

      {/* 1. 命局格局 - 五维分析 */}
      <View className="section-card">
        <Text className="section-title">命局格局</Text>
        <View className="geju-header">
          <Text className="ge-name">{String(geju.ge_name || "普通格局")}</Text>
          <Text className="ge-level">{String(geju.ge_level || "中等格局")}</Text>
        </View>
        <View className="geju-dimensions">
          {geju.nature && (
            <View className="dimension-item">
              <Text className="dim-label">性格特质</Text>
              <Text className="dim-value">{String(geju.nature)}</Text>
            </View>
          )}
          {geju.career && (
            <View className="dimension-item">
              <Text className="dim-label">事业方向</Text>
              <Text className="dim-value">{String(geju.career)}</Text>
            </View>
          )}
          {geju.wealth && (
            <View className="dimension-item">
              <Text className="dim-label">财运特点</Text>
              <Text className="dim-value">{String(geju.wealth)}</Text>
            </View>
          )}
          {geju.marriage && (
            <View className="dimension-item">
              <Text className="dim-label">感情婚姻</Text>
              <Text className="dim-value">{String(geju.marriage)}</Text>
            </View>
          )}
          {geju.health && (
            <View className="dimension-item">
              <Text className="dim-label">健康注意</Text>
              <Text className="dim-value">{String(geju.health)}</Text>
            </View>
          )}
        </View>
        <View className="yongshen-box">
          <View className="ys-item">
            <Text className="ys-label">用神</Text>
            <Text className="ys-value">{String(yongshen.yongshen || "-")}</Text>
          </View>
          <View className="ys-item">
            <Text className="ys-label">忌神</Text>
            <Text className="ys-value">{String(yongshen.jishen || "-")}</Text>
          </View>
          <View className="ys-item">
            <Text className="ys-label">喜神</Text>
            <Text className="ys-value">{String(yongshen.xishen || "-")}</Text>
          </View>
        </View>
      </View>

      {/* 2. 大运走势 - 人生阶段 */}
      {report.dayun_analysis && report.dayun_analysis.length > 0 && (
        <View className="section-card">
          <Text className="section-title">大运走势</Text>
          {report.dayun_analysis.map((d, i) => {
            const item = d as Record<string, unknown>;
            return (
              <View className="dayun-item" key={i}>
                <View className="dayun-header">
                  <Text className="dayun-gz">{String(item.ganzhi || `第${i + 1}步`)}</Text>
                  <Text className="dayun-age">{String(item.age_range || "")}岁</Text>
                </View>
                {item.comment && (
                  <Text className="dayun-comment">{String(item.comment)}</Text>
                )}
              </View>
            );
          })}
        </View>
      )}

      {/* 3. 流年详批 - 年度深度分析 */}
      {liunian.year && (
        <View className="section-card">
          <Text className="section-title">流年详批</Text>
          <View className="year-overview">
            <Text className="year-title">
              {String(liunian.year)}年 {String(liunian.liunian_ganzhi)}年
            </Text>
            <View className="year-score-box">
              <Text className="score-label">年度评分</Text>
              <Text className="score-value">{Number(liunian.year_score || 0)}分</Text>
            </View>
            {liunian.base_tone && (
              <Text className="base-tone">{String(liunian.base_tone)}</Text>
            )}
            {liunian.keywords && Array.isArray(liunian.keywords) && (
              <View className="keywords">
                {(liunian.keywords as string[]).map((kw, i) => (
                  <Text key={i} className="keyword-tag">{kw}</Text>
                ))}
              </View>
            )}
          </View>

          {/* 犯太岁提醒 */}
          {taisui.is_fan && Array.isArray(taisui.types) && (taisui.types as string[]).length > 0 && (
            <View className="taisui-box">
              <Text className="taisui-title">犯太岁提醒</Text>
              {(taisui.types as string[]).map((t, i) => (
                <Text key={i} className="taisui-type">{t}</Text>
              ))}
              {taisuiRemedies.length > 0 && (
                <View className="remedies">
                  <Text className="remedy-title">化解建议</Text>
                  {taisuiRemedies.map((r, i) => (
                    <Text key={i} className="remedy-item">· {r}</Text>
                  ))}
                </View>
              )}
            </View>
          )}

          {/* 月度运势 */}
          {monthlyDetail.length > 0 && (
            <View className="monthly-section">
              <Text className="sub-title">逐月运势</Text>
              {monthlyDetail.map((m, i) => (
                <View className="month-item" key={i}>
                  <View className="month-header">
                    <Text className="month-name">{String(m.month_name || "")}</Text>
                    <Text className="month-score">{Number(m.score || 0)}分</Text>
                  </View>
                  <View className="month-bar">
                    <View className="month-fill" style={{ width: `${Number(m.score || 0)}%` }} />
                  </View>
                  {m.advice && (
                    <Text className="month-advice">{String(m.advice)}</Text>
                  )}
                </View>
              ))}
            </View>
          )}

          {/* 幸运元素 */}
          {luckyElements.color && (
            <View className="lucky-section">
              <Text className="sub-title">幸运指南</Text>
              <View className="lucky-grid">
                <View className="lucky-item">
                  <Text className="lucky-label">幸运色</Text>
                  <Text className="lucky-value">{String(luckyElements.color)}</Text>
                </View>
                <View className="lucky-item">
                  <Text className="lucky-label">吉方位</Text>
                  <Text className="lucky-value">{String(luckyElements.direction)}</Text>
                </View>
                <View className="lucky-item">
                  <Text className="lucky-label">幸运数</Text>
                  <Text className="lucky-value">{String(luckyElements.number)}</Text>
                </View>
              </View>
            </View>
          )}
        </View>
      )}

      {/* 4. 综合总结 - LLM 深度分析 */}
      {report.summary && (
        <View className="section-card summary-card">
          <Text className="section-title">年度总结</Text>
          <Text className="summary-content">{report.summary}</Text>
        </View>
      )}

      {/* 5. 十年趋势图 */}
      {decadeTrend.length > 0 && (
        <View className="section-card">
          <Text className="section-title">十年趋势</Text>
          <View className="decade-chart">
            {decadeTrend.map((y, i) => (
              <View className="decade-item" key={i}>
                <Text className="decade-year">{String(y.year || "")}</Text>
                <View className="decade-bar">
                  <View className="decade-fill" style={{ width: `${Number(y.score || 0)}%` }} />
                </View>
                <Text className="decade-score">{Number(y.score || 0)}</Text>
              </View>
            ))}
          </View>
        </View>
      )}

      {/* 免责声明 */}
      <View className="disclaimer">
        <Text className="disclaimer-text">
          本报告由 AI 命理引擎生成，仅供参考娱乐，不构成任何决策建议。命运掌握在自己手中，积极行动方能改变人生。
        </Text>
      </View>

      {/* 分享海报（Canvas 绘制，可直接保存相册） */}
      {cardData && (
        <SharePoster
          visible={showShareCard}
          title="年度详批"
          subtitle={`${String((cardData.data as Record<string, unknown>).year || new Date().getFullYear())}年 · ${String((cardData.data as Record<string, unknown>).liunian_ganzhi || "")}`}
          score={Number((cardData.data as Record<string, unknown>).year_score || 0)}
          scoreLabel="年度运势评分"
          keywords={
            (((cardData.data as Record<string, unknown>).keywords as string[]) || []).slice(0, 4)
          }
          comment={String((cardData.data as Record<string, unknown>).summary || "")}
          onClose={() => setShowShareCard(false)}
        />
      )}
    </View>
  );
}
