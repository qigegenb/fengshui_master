/**
 * 户型风水分析页
 * 顶部: 综合评分 + 一句话
 * 中部: 八宫图（3×3 网格，逐宫吉凶标色 + 房间名 + 游年星）
 * Tabs: 缺点 | 化解 | 优点
 * 底部: 大师详解（LLM 叙述，可展开）+ 追问
 */

import { useState, useEffect } from "react";
import { View, Text, Input, ScrollView } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { api } from "../../services/api";
import { useStore } from "../../stores";
import ScoreRing from "../../components/ScoreRing";
import "./index.scss";

interface PalaceIssue {
  type: string;
  star: string;
  severity: string;
  impact: string;
  remedies: string[];
  rooms: string[];
}

interface Palace {
  direction: string;
  star: string;
  auspicious: boolean;
  rooms: string[];
  issues: PalaceIssue[];
}

interface Highlight {
  direction: string;
  star: string;
  rooms: string[];
  impact: string;
  brief: string;
}

interface ExternalIssue {
  type: string;
  severity: string;
  impact: string;
  remedies: string[];
  brief: string;
}

interface FloorAnalysis {
  palaces: Palace[];
  highlights: Highlight[];
  external_issues: ExternalIssue[];
  score: number;
  house_gua: string;
  life_gua: string;
  compatibility: string;
}

interface ReportCard {
  type: string;
  title: string;
  data: unknown;
}

interface ReportData {
  report_id: string;
  summary: { headline: string; score: number; overview?: string };
  cards: ReportCard[];
  floor_analysis?: FloorAnalysis | null;
}

// 九宫格布局（北在上）
const GRID_ROWS: string[][] = [
  ["西北", "北", "东北"],
  ["西", "中", "东"],
  ["西南", "南", "东南"],
];

const SEVERITY_META: Record<string, { width: string; cls: string }> = {
  重: { width: "100%", cls: "sev-heavy" },
  中: { width: "60%", cls: "sev-medium" },
  轻: { width: "30%", cls: "sev-light" },
};

type TabKey = "issues" | "remedies" | "highlights";

export default function Report() {
  const [report, setReport] = useState<ReportData | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<TabKey>("issues");
  const [showDetail, setShowDetail] = useState(false);
  const [askText, setAskText] = useState("");
  const [askResult, setAskResult] = useState<string | null>(null);
  const { birthTime, isMale, doorDirection, floorPlanData, reportData, reportId, setReport: saveReport } = useStore();

  useEffect(() => {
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

  const fa = report.floor_analysis;
  const palaceMap: Record<string, Palace> = {};
  if (fa) {
    fa.palaces.forEach((p) => {
      palaceMap[p.direction] = p;
    });
  }

  // 汇总所有问题（宫位问题 + 外煞）
  const allIssues: Array<PalaceIssue & { direction: string }> = [];
  if (fa) {
    fa.palaces.forEach((p) => {
      p.issues.forEach((iss) => allIssues.push({ ...iss, direction: p.direction }));
    });
    fa.external_issues.forEach((ei) =>
      allIssues.push({
        type: ei.type,
        star: "",
        severity: ei.severity,
        impact: ei.impact,
        remedies: ei.remedies,
        rooms: [],
        direction: "外环境",
      })
    );
  }

  const score = fa ? fa.score : report.summary.score;
  const headline = report.summary.headline;

  return (
    <View className="report-page">
      <ScrollView scrollY className="page-scroll">
        {/* ===== 顶部评分 ===== */}
        <View className="summary-card">
          <ScoreRing score={score} size={160} />
          <View className="summary-info">
            <Text className="summary-headline">{headline}</Text>
            {fa && (
              <Text className="summary-gua">
                {fa.life_gua}命 · {fa.house_gua}宅 ·{" "}
                {fa.compatibility.includes("吉") ? "宅命相配" : "宅命不配"}
              </Text>
            )}
            {report.summary.overview && (
              <Text className="summary-overview">{report.summary.overview}</Text>
            )}
          </View>
        </View>

        {/* ===== 八宫图 ===== */}
        {fa && (
          <View className="palace-section">
            <Text className="section-heading">户型九宫吉凶图</Text>
            <View className="palace-grid">
              {GRID_ROWS.map((row, ri) => (
                <View key={ri} className="palace-row">
                  {row.map((dir) => {
                    if (dir === "中") {
                      return (
                        <View key={dir} className="palace-cell center">
                          <Text className="cell-star">宅命</Text>
                          <Text className="cell-room">{fa.house_gua}宅</Text>
                        </View>
                      );
                    }
                    const p = palaceMap[dir];
                    const cls = p ? (p.auspicious ? "good" : "bad") : "";
                    return (
                      <View key={dir} className={`palace-cell ${cls}`}>
                        <Text className="cell-dir">{dir}</Text>
                        <Text className="cell-star">{p?.star || ""}</Text>
                        <Text className="cell-room">{p?.rooms?.join("·") || "—"}</Text>
                      </View>
                    );
                  })}
                </View>
              ))}
            </View>
            <View className="palace-legend">
              <View className="legend-item">
                <View className="legend-dot good" />
                <Text>吉位</Text>
              </View>
              <View className="legend-item">
                <View className="legend-dot bad" />
                <Text>凶位</Text>
              </View>
            </View>
          </View>
        )}

        {/* ===== Tabs ===== */}
        {fa && (
          <View className="tabs-section">
            <View className="tab-bar">
              <View
                className={`tab ${activeTab === "issues" ? "active" : ""}`}
                onClick={() => setActiveTab("issues")}
              >
                <Text>缺点 ({allIssues.length})</Text>
              </View>
              <View
                className={`tab ${activeTab === "remedies" ? "active" : ""}`}
                onClick={() => setActiveTab("remedies")}
              >
                <Text>化解</Text>
              </View>
              <View
                className={`tab ${activeTab === "highlights" ? "active" : ""}`}
                onClick={() => setActiveTab("highlights")}
              >
                <Text>优点 ({fa.highlights.length})</Text>
              </View>
            </View>

            {/* 缺点 */}
            {activeTab === "issues" && (
              <View className="tab-content">
                {allIssues.length === 0 && (
                  <Text className="empty-tip">格局方正，无明显问题</Text>
                )}
                {allIssues.map((iss, i) => {
                  const sev = SEVERITY_META[iss.severity] || SEVERITY_META["中"];
                  return (
                    <View key={i} className="issue-block">
                      <View className="issue-top">
                        <Text className="issue-name">
                          {iss.rooms.length > 0 ? iss.rooms.join("·") : iss.direction} · {iss.type}
                        </Text>
                        <View className={`sev-badge ${sev.cls}`}>
                          <Text>{iss.severity}</Text>
                        </View>
                      </View>
                      <View className="sev-bar-track">
                        <View className={`sev-bar-fill ${sev.cls}`} style={{ width: sev.width }} />
                      </View>
                      <Text className="issue-impact">{iss.impact}</Text>
                    </View>
                  );
                })}
              </View>
            )}

            {/* 化解 */}
            {activeTab === "remedies" && (
              <View className="tab-content">
                {allIssues.length === 0 && (
                  <Text className="empty-tip">无需化解，保持整洁即可</Text>
                )}
                {allIssues.map((iss, i) => (
                  <View key={i} className="remedy-block">
                    <Text className="remedy-title">
                      {iss.rooms.length > 0 ? iss.rooms.join("·") : iss.direction} · {iss.type} 化解方案
                    </Text>
                    {iss.remedies.map((r, ri) => (
                      <View key={ri} className="remedy-step">
                        <View className="step-num">
                          <Text>{ri + 1}</Text>
                        </View>
                        <Text className="step-text">{r}</Text>
                      </View>
                    ))}
                  </View>
                ))}
              </View>
            )}

            {/* 优点 */}
            {activeTab === "highlights" && (
              <View className="tab-content">
                {fa.highlights.length === 0 && (
                  <Text className="empty-tip">暂无明显吉位</Text>
                )}
                {fa.highlights.map((h, i) => (
                  <View key={i} className="highlight-block">
                    <View className="highlight-top">
                      <Text className="highlight-name">
                        ⭐ {h.rooms.length > 0 ? h.rooms.join("·") : h.direction} · {h.star}位
                      </Text>
                    </View>
                    <Text className="highlight-brief">{h.brief}</Text>
                    <Text className="highlight-impact">{h.impact}</Text>
                  </View>
                ))}
              </View>
            )}
          </View>
        )}

        {/* ===== 大师详解（LLM 叙述，折叠） ===== */}
        {report.cards.length > 0 && (
          <View className="detail-section">
            <View className="detail-toggle" onClick={() => setShowDetail(!showDetail)}>
              <Text className="detail-toggle-text">
                {showDetail ? "收起大师详解 ▲" : "展开大师详解 ▼"}
              </Text>
            </View>
            {showDetail && (
              <View className="detail-cards">
                {report.cards.map((card, i) => {
                  const data = card.data as Record<string, unknown>;
                  const text =
                    typeof data === "string"
                      ? data
                      : data?.description
                      ? String(data.description)
                      : data?.text
                      ? String(data.text)
                      : "";
                  return (
                    <View key={i} className="detail-card">
                      <Text className="detail-card-title">{card.title}</Text>
                      {text ? (
                        <Text className="detail-card-text">{text}</Text>
                      ) : (
                        <Text className="detail-card-text">
                          {JSON.stringify(data)}
                        </Text>
                      )}
                    </View>
                  );
                })}
              </View>
            )}
          </View>
        )}

        {/* ===== 追问 ===== */}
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
      </ScrollView>
    </View>
  );
}
