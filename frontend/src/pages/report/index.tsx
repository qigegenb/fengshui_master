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
  summary: { headline: string; score: number; overview?: string };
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
      case "bazi": {
        const favorable = data.favorable_elements;
        const favorableStr = Array.isArray(favorable)
          ? (favorable as string[]).join("、")
          : String(favorable || "");
        return (
          <View key={card.title} className="report-card">
            <Text className="card-title">{card.title}</Text>
            <View className="card-body">
              <Text className="info-line">日主: {String(data.day_master || "")}</Text>
              <Text className="info-line">旺衰: {String(data.strength || "")}</Text>
              <Text className="info-line">喜用: {favorableStr}</Text>
              {data.description && (
                <Text className="narrative-text">{String(data.description)}</Text>
              )}
              {data.current_dayun && (
                <Text className="narrative-text">{String(data.current_dayun)}</Text>
              )}
            </View>
          </View>
        );
      }
      case "house_match": {
        const compat = String(data.compatibility || "");
        const isJi = compat.includes("吉");
        return (
          <View key={card.title} className="report-card">
            <Text className="card-title">{card.title}</Text>
            <View className="card-body">
              <Text className="info-line">命卦: {String(data.life_gua || "")}</Text>
              <Text className="info-line">宅卦: {String(data.house_gua || "")}</Text>
              <Text className="info-line">配合: {compat}</Text>
              <View className="progress-bar">
                <View
                  className="progress-fill"
                  style={{ width: isJi ? "85%" : "40%" }}
                />
              </View>
              {data.description && (
                <Text className="narrative-text">{String(data.description)}</Text>
              )}
              {Array.isArray(data.auspicious_areas) && (
                <View className="areas-list">
                  {(data.auspicious_areas as string[]).map((a, i) => (
                    <Text key={i} className="area-item auspicious">{a}</Text>
                  ))}
                </View>
              )}
              {Array.isArray(data.inauspicious_areas) && (
                <View className="areas-list">
                  {(data.inauspicious_areas as string[]).map((a, i) => (
                    <Text key={i} className="area-item inauspicious">{a}</Text>
                  ))}
                </View>
              )}
            </View>
          </View>
        );
      }
      case "issues": {
        // 兼容两种格式: 数组 或 {issues_list: [...]} 对象
        let issues: Array<Record<string, unknown>> = [];
        if (Array.isArray(data)) {
          issues = data as Array<Record<string, unknown>>;
        } else if (Array.isArray(data.issues_list)) {
          issues = data.issues_list as Array<Record<string, unknown>>;
        }
        return (
          <View key={card.title} className="report-card">
            <Text className="card-title">{card.title}</Text>
            <View className="card-body">
              {data.description && (
                <Text className="narrative-text">{String(data.description)}</Text>
              )}
              {issues.map((issue, i) => (
                <IssueCard
                  key={i}
                  issue={{
                    name: String(issue.title || issue.name || issue.palace || ""),
                    severity: (issue.severity as "轻" | "中" | "重") || "中",
                    impact: String(issue.description || issue.impact || ""),
                    remedy: String(issue.remedy || issue.suggestion || ""),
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
        const period = data.period as number | string;
        let starGrid: string[][];
        if (Array.isArray(grid) && grid.length > 0 && Array.isArray(grid[0])) {
          const firstCell = (grid[0] as unknown[])[0];
          if (typeof firstCell === "string") {
            starGrid = grid as string[][];
          } else if (typeof firstCell === "object" && firstCell !== null) {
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
              <FlyingStarGrid grid={starGrid} period={typeof period === "number" ? period : 9} />
              {data.description && (
                <Text className="narrative-text">{String(data.description)}</Text>
              )}
              {Array.isArray(data.key_palaces) && (
                <View className="palaces-list">
                  {(data.key_palaces as Array<Record<string, unknown>>).map((p, i) => (
                    <View key={i} className="palace-item">
                      <Text className="palace-dir">{String(p.direction || "")}</Text>
                      <Text className="palace-info">{String(p.influence || "")}</Text>
                      {p.advice && <Text className="palace-advice">{String(p.advice)}</Text>}
                    </View>
                  ))}
                </View>
              )}
              {Array.isArray(data.remedies) && (
                <View className="remedies-list">
                  {(data.remedies as Array<Record<string, unknown>>).map((r, i) => (
                    <View key={i} className="remedy-item">
                      <Text className="remedy-area">{String(r.area || "")}</Text>
                      <Text className="remedy-text">{String(r.suggestion || "")}</Text>
                    </View>
                  ))}
                </View>
              )}
            </View>
          </View>
        );
      }
      default:
        return (
          <View key={card.title} className="report-card">
            <Text className="card-title">{card.title}</Text>
            <View className="card-body">
              {typeof data === "string" ? (
                <Text className="narrative-text">{data}</Text>
              ) : (
                <Text className="narrative-text">{JSON.stringify(data, null, 2)}</Text>
              )}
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
        {report.summary.overview && (
          <Text className="summary-overview">{report.summary.overview}</Text>
        )}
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
