/**
 * 报告页 - 纵向卡片流渲染 + 追问
 * 按 card.type 分发到对应组件
 */

import { useState, useEffect } from "react";
import { View, Text, Input, ScrollView } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { api } from "../../services/api";
import { useStore } from "../../stores";
import ScoreRing from "../../components/ScoreRing";
import IssueCard from "../../components/IssueCard";
import FlyingStarGrid from "../../components/FlyingStarGrid";
import "./index.scss";

interface ReportCard {
  type: string;
  title: string;
  data: unknown;
}

interface ReportData {
  report_id: string;
  summary: { headline: string; score: number };
  cards: ReportCard[];
  rules_traced: string[];
}

export default function Report() {
  const [report, setReport] = useState<ReportData | null>(null);
  const [loading, setLoading] = useState(true);
  const [askText, setAskText] = useState("");
  const [askResult, setAskResult] = useState<string | null>(null);
  const { birthTime, isMale, doorDirection, floorPlanData, reportData, reportId, setReport: saveReport } = useStore();

  useEffect(() => {
    // 如果 store 中已有报告数据，直接使用
    if (reportData && reportId) {
      setReport(reportData as ReportData);
      setLoading(false);
    } else {
      generateReport();
    }
  }, []);

  const generateReport = async () => {
    if (!birthTime) {
      Taro.showToast({ title: "请先填写八字", icon: "none" });
      Taro.navigateBack();
      return;
    }
    setLoading(true);
    try {
      const fpData = floorPlanData as Record<string, unknown> | null;
      const result = await api.report({
        birth_time: birthTime,
        is_male: isMale,
        door_direction: doorDirection,
        rooms_annotation: fpData?.rooms as Array<{ name: string; polygon: number[][] }> | undefined,
      });
      saveReport(result.report_id, result);
      setReport(result);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const onAsk = async () => {
    if (!askText.trim() || !report) return;
    try {
      const result = await api.ask(report.report_id, askText);
      setAskResult(result.answer);
      setAskText("");
    } catch (err) {
      console.error(err);
    }
  };

  const goAskPage = () => {
    if (report) {
      Taro.navigateTo({ url: "/pages/ask/index" });
    }
  };

  const renderCard = (card: ReportCard) => {
    const data = card.data as Record<string, unknown>;
    switch (card.type) {
      case "bazi":
        return (
          <View key={card.title} className="report-card">
            <Text className="card-title">{card.title}</Text>
            <View className="card-body">
              <Text className="info-line">日主: {String(data.day_master || "")}</Text>
              <Text className="info-line">旺衰: {String(data.strength || "")}</Text>
              <Text className="info-line">
                喜用:{" "}
                {Array.isArray(data.favorable_elements)
                  ? (data.favorable_elements as string[]).join("、")
                  : ""}
              </Text>
            </View>
          </View>
        );
      case "house_match":
        return (
          <View key={card.title} className="report-card">
            <Text className="card-title">{card.title}</Text>
            <View className="card-body">
              <Text className="info-line">命卦: {String(data.life_gua || "")}</Text>
              <Text className="info-line">宅卦: {String(data.house_gua || "")}</Text>
              <Text className="info-line">配合: {String(data.compatibility || "")}</Text>
              <View className="progress-bar">
                <View
                  className="progress-fill"
                  style={{ width: `${data.compatibility === "吉" ? 85 : 40}%` }}
                />
              </View>
            </View>
          </View>
        );
      case "issues": {
        const issues = Array.isArray(data) ? data : [];
        return (
          <View key={card.title} className="report-card">
            <Text className="card-title">{card.title}</Text>
            <View className="card-body">
              {issues.map((issue: Record<string, unknown>, i: number) => (
                <IssueCard
                  key={i}
                  issue={{
                    name: String(issue.name || issue.palace || ""),
                    severity: (issue.severity as "轻" | "中" | "重") || "轻",
                    impact: String(issue.impact || ""),
                    remedy: String(issue.remedy || ""),
                    rule: issue.rule ? String(issue.rule) : undefined,
                  }}
                />
              ))}
            </View>
          </View>
        );
      }
      case "flying_stars": {
        const grid = data.grid as unknown;
        const period = data.period as number;
        // Handle grid format - could be string[][] or Array<Array<{period_star, mountain_star, facing_star}>>
        let starGrid: string[][];
        if (Array.isArray(grid) && grid.length > 0 && Array.isArray(grid[0])) {
          const firstCell = (grid[0] as unknown[])[0];
          if (typeof firstCell === "string") {
            starGrid = grid as string[][];
          } else if (typeof firstCell === "object" && firstCell !== null) {
            // Object format - extract period_star
            starGrid = (grid as unknown as Record<string, number>[][]).map((row) =>
              row.map((cell) => String(cell.period_star || cell.mountain_star || ""))
            );
          } else {
            starGrid = [["1", "2", "3"], ["4", "5", "6"], ["7", "8", "9"]];
          }
        } else {
          starGrid = [["1", "2", "3"], ["4", "5", "6"], ["7", "8", "9"]];
        }
        return (
          <View key={card.title} className="report-card">
            <Text className="card-title">{card.title}</Text>
            <View className="card-body">
              <FlyingStarGrid grid={starGrid} period={period} />
            </View>
          </View>
        );
      }
      default:
        return (
          <View key={card.title} className="report-card">
            <Text className="card-title">{card.title}</Text>
            <View className="card-body">
              <Text className="info-line">
                {typeof data === "string" ? data : JSON.stringify(data)}
              </Text>
            </View>
          </View>
        );
    }
  };

  if (loading)
    return (
      <View className="report-page">
        <View className="loading">
          <Text>大师正在推演...</Text>
        </View>
      </View>
    );

  if (!report)
    return (
      <View className="report-page">
        <View className="loading">
          <Text>加载失败，请重试</Text>
        </View>
      </View>
    );

  return (
    <View className="report-page">
      {/* 摘要 */}
      <View className="summary-card">
        <ScoreRing score={report.summary.score} size={180} />
        <Text className="summary-headline">{report.summary.headline}</Text>
      </View>

      {/* 卡片流 */}
      <ScrollView scrollY className="cards-scroll" style={{ flex: 1 }}>
        {report.cards.map(renderCard)}

        {/* 规则追溯 */}
        {report.rules_traced.length > 0 && (
          <View className="rules-section">
            <Text className="rules-title">规则追溯</Text>
            <View className="rules-tags">
              {report.rules_traced.map((rule) => (
                <Text key={rule} className="rule-tag">
                  {rule}
                </Text>
              ))}
            </View>
          </View>
        )}
      </ScrollView>

      {/* 追问 */}
      <View className="ask-section">
        {askResult && (
          <View className="ask-result">
            <Text className="ask-answer">{askResult}</Text>
          </View>
        )}
        <View className="ask-input-row">
          <Input
            className="ask-input"
            placeholder="有问题问大师..."
            value={askText}
            onInput={(e) => setAskText(e.detail.value)}
            onConfirm={onAsk}
          />
          <View className="ask-btn" onClick={onAsk}>
            <Text>发送</Text>
          </View>
        </View>
        <View className="ask-more" onClick={goAskPage}>
          <Text>进入追问页 →</Text>
        </View>
      </View>
    </View>
  );
}
