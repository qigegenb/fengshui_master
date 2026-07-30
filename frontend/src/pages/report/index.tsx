/**
 * 住宅匹配度报告页
 * 顶部: 综合评分 + 一句话
 * 宅命相配分析卡（优先展示）
 * 当前户型关注点与化解参考（优先展示）
 * 八宫图（3×3 网格，逐宫吉凶标色 + 房间名 + 游年星）
 * 吉位亮点
 * 底部: 大师详解（LLM 叙述，可展开）+ 追问
 */

import { useState, useEffect } from "react";
import { View, Text, Input, ScrollView } from "@tarojs/components";
import Taro, { useRouter } from "@tarojs/taro";
import { api } from "../../services/api";
import { useStore } from "../../stores";
import { useShare } from "../../hooks/useShare";
import ScoreRing from "../../components/ScoreRing";
import TaijiLoader from "../../components/TaijiLoader";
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

interface HouseMatchData {
  life_gua?: string;
  life_group?: string;
  house_gua?: string;
  house_group?: string;
  compatibility?: string;
  compatibility_detail?: string;
  auspicious_directions?: string[];
  inauspicious_directions?: string[];
  分析?: string;
  概述?: string;
  简述?: string;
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

// 八宅游年八星的大白话释义（用于九宫格显示与点击弹层详情）
const STAR_INFO: Record<string, { brief: string; detail: string }> = {
  生气: { brief: "旺财旺丁", detail: "第一吉星。主事业财运、贵人相助、生机勃勃，此方位宜作主卧、书房或大门。" },
  天医: { brief: "健康平安", detail: "第二吉星。主健康无病、贵人扶持，此方位宜作卧室或厨房，有利家人身体。" },
  延年: { brief: "感情和睦", detail: "第三吉星。主感情婚姻、家庭和睦、长寿，此方位宜作卧室，有利夫妻恩爱。" },
  伏位: { brief: "平稳安定", detail: "小吉星。主平稳、安静、守成，此方位宜作书房或供奉神位，不宜大动。" },
  祸害: { brief: "口舌是非", detail: "小凶星。主口舌争端、小人纠缠，此方位不宜作大门或主卧，宜作储物间、卫生间。" },
  六煞: { brief: "烂桃花", detail: "次凶星。主感情波折、桃花烂缘、家庭不宁，此方位不宜作卧室或大门。" },
  五鬼: { brief: "破财招灾", detail: "大凶星。主破财、意外、小人暗算，此方位不宜作大门、卧室或厨房，宜作储物间。" },
  绝命: { brief: "最凶之位", detail: "至凶星。主重病、破财、意外，此方位绝对不宜作大门或卧室，宜作储物间或卫生间。" },
};

interface CardLine {
  text: string;
  bullet?: boolean;
}

// LLM 卡片 data 常见英文字段名 → 中文别名（LLM 有时返回英文 key，
// 统一译成中文，避免用户看到 day_master、favorable_elements 这类字段名）
const KEY_LABELS: Record<string, string> = {
  day_master: "日主",
  strength: "身强弱",
  favorable_elements: "喜用神",
  unfavorable_elements: "忌神",
  personality: "性格特点",
  brief: "简述",
  advice: "建议",
  major_luck: "大运",
  annual_luck: "流年",
  life_gua: "命卦",
  house_gua: "宅卦",
  match: "宅命匹配",
  compatibility: "相配程度",
  auspicious_directions: "吉方位",
  inauspicious_directions: "凶方位",
  usage_advice: "用法建议",
  overview: "概述",
  key_palaces: "重点宫位",
  issues: "重点问题",
  remedies: "化解方案",
  tips: "温馨提示",
  score: "评分",
  headline: "总评",
  direction: "方位",
  star: "游年星",
  room: "房间",
  element: "五行",
};

function keyLabel(k: string): string {
  return KEY_LABELS[k] || k;
}

// 将 LLM 卡片 data（字符串 / 字符串数组 / 对象数组 混合结构）扁平化为可读文本行，
// 避免直接 JSON.stringify 原文糊屏；英文字段名统一译成中文
function cardDataToLines(data: unknown): CardLine[] {
  const lines: CardLine[] = [];
  const pushVal = (v: unknown) => {
    if (v == null) return;
    if (typeof v === "string") {
      if (v.trim()) lines.push({ text: v });
    } else if (typeof v === "number") {
      lines.push({ text: String(v) });
    } else if (Array.isArray(v)) {
      v.forEach((item) => {
        if (typeof item === "string") {
          if (item.trim()) lines.push({ text: item, bullet: true });
        } else if (item && typeof item === "object") {
          const parts = Object.values(item as Record<string, unknown>).filter(
            (x) => typeof x === "string"
          ) as string[];
          if (parts.length) lines.push({ text: parts.join("，"), bullet: true });
        }
      });
    } else if (typeof v === "object") {
      Object.entries(v as Record<string, unknown>).forEach(([k, val]) => {
        const lab = keyLabel(k);
        if (typeof val === "string") {
          if (val.trim()) lines.push({ text: `${lab}：${val}` });
        } else if (typeof val === "number") {
          lines.push({ text: `${lab}：${val}` });
        } else if (Array.isArray(val)) {
          const strs = val.filter(
            (x) => typeof x === "string" && (x as string).trim()
          ) as string[];
          if (strs.length && strs.every((s) => s.length <= 8)) {
            // 短条目（五行、方位等关键词）内联成一行
            lines.push({ text: `${lab}：${strs.join("、")}` });
          } else {
            lines.push({ text: `${lab}：` });
            pushVal(val);
          }
        } else if (val && typeof val === "object") {
          lines.push({ text: `${lab}：` });
          pushVal(val);
        }
      });
    }
  };
  pushVal(data);
  return lines;
}

// 兜底：LLM 可能仍在 overview 结尾附加免责语，前端统一剥离（免责一律放页脚展示）
function stripDisclaimer(text: string): string {
  if (!text) return text;
  const KEYS = ["理性看待", "仅供参考", "绝对承诺", "不构成任何", "传统文化视角", "居家参考", "请理性"];
  const parts = text.split(/([。！？])/);
  let result = "";
  for (let i = 0; i < parts.length; i += 2) {
    const sent = parts[i];
    const delim = parts[i + 1] || "";
    if (KEYS.some((k) => sent.includes(k))) continue; // 跳过含免责关键词的句子
    result += sent + delim;
  }
  return result.trim();
}

// 东四命宜住东四宅（门朝西/西北/西南/东北），西四命宜住西四宅（门朝东/东南/南/北）
const EAST_DOOR_DIRS = ["西", "西北", "西南", "东北"];
const WEST_DOOR_DIRS = ["东", "东南", "南", "北"];

export default function Report() {
  const [report, setReport] = useState<ReportData | null>(null);
  const [loading, setLoading] = useState(true);
  const [showDetail, setShowDetail] = useState(false);
  const [askText, setAskText] = useState("");
  const [askResult, setAskResult] = useState<string | null>(null);
  const [palaceDetail, setPalaceDetail] = useState<Palace | null>(null);
  const { birthTime, isMale, doorDirection, floorPlanData, reportData, reportId, setReport: saveReport } = useStore();
  const router = useRouter();

  // 接通转发/朋友圈分享（path 带报告 id，接收者可直接复看）
  useShare(() => ({
    title: report
      ? `我的家居风水报告：综合评分${report.summary?.score ?? ""}分`
      : "风生水起 · 家居风水报告",
    path: report ? `/pages/report/index?id=${report.report_id}` : "/pages/index/index",
  }));

  useEffect(() => {
    const sharedId = router.params.id;
    if (reportData && reportId && (!sharedId || sharedId === reportId)) {
      // 本人刚生成的报告，直接用本地数据
      setReport(reportData as ReportData);
      setLoading(false);
    } else if (sharedId) {
      // 分享回流：接收者本地无数据，按 id 拉取
      loadSharedReport(sharedId);
    } else {
      generateReport();
    }
  }, []);

  const loadSharedReport = async (id: string) => {
    setLoading(true);
    try {
      const result = await api.getReport(id);
      saveReport(result.report_id, result);
      setReport(result as unknown as ReportData);
    } catch (err) {
      console.error(err);
      Taro.showToast({ title: "报告不存在或已过期", icon: "none" });
    } finally {
      setLoading(false);
    }
  };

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
        openid: Taro.getStorageSync("openid") || "",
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
        <View className="loading loading-taiji">
          <TaijiLoader text="天机推演中..." subText="结合八字与宅盘深度演算" />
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

  // 宅命相配卡片数据（从 LLM cards 中提取）
  const houseMatchCard = report.cards.find((c) => c.type === "house_match");
  const hm = (houseMatchCard?.data || {}) as HouseMatchData;
  const hmMatched = (hm.compatibility || "").includes("吉") || (fa ? fa.compatibility.includes("吉") : false);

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
              <Text className="summary-overview">{stripDisclaimer(report.summary.overview)}</Text>
            )}
          </View>
        </View>

        {/* ===== 宅命相配分析（优先展示） ===== */}
        {(hm.life_gua || fa) && (
          <View className="compat-section">
            <Text className="section-heading">宅命相配分析</Text>
            <View className={`compat-badge ${hmMatched ? "good" : "bad"}`}>
              <Text>{hmMatched ? "宅命相配" : "宅命不配"}</Text>
            </View>
            <View className="compat-gua-row">
              <View className="compat-gua-item">
                <Text className="compat-gua-name">{hm.life_gua || fa?.life_gua || ""}命</Text>
                <Text className="compat-gua-group">{hm.life_group || ""}</Text>
              </View>
              <Text className="compat-vs">↔</Text>
              <View className="compat-gua-item">
                <Text className="compat-gua-name">{hm.house_gua || fa?.house_gua || ""}宅</Text>
                <Text className="compat-gua-group">{hm.house_group || ""}</Text>
              </View>
            </View>
            {hm.auspicious_directions && hm.auspicious_directions.length > 0 && (
              <View className="compat-dirs">
                <Text className="compat-dirs-label">您的吉方位</Text>
                <View className="compat-chips">
                  {hm.auspicious_directions.map((d) => (
                    <View key={d} className="dir-chip good">
                      <Text>{d}</Text>
                    </View>
                  ))}
                </View>
              </View>
            )}
            {hm.inauspicious_directions && hm.inauspicious_directions.length > 0 && (
              <View className="compat-dirs">
                <Text className="compat-dirs-label">需留意方位</Text>
                <View className="compat-chips">
                  {hm.inauspicious_directions.map((d) => (
                    <View key={d} className="dir-chip bad">
                      <Text>{d}</Text>
                    </View>
                  ))}
                </View>
              </View>
            )}
            <Text className="compat-tip">
              {hm.分析 || hm.概述 || hm.简述 || (hmMatched
                ? `您的命卦属${hm.life_group || ""}，与当前${hm.house_gua || fa?.house_gua || ""}宅相配，居住气场和谐。`
                : `您的命卦属${hm.life_group || ""}，宜住${(hm.life_group || "").includes("东") ? "东四宅（门朝" + EAST_DOOR_DIRS.join("/") + "）" : "西四宅（门朝" + WEST_DOOR_DIRS.join("/") + "）"}，可通过床位/办公桌朝向吉方位来调和。`)}
            </Text>
          </View>
        )}

        {/* ===== 当前户型关注点与化解参考（优先展示） ===== */}
        {fa && (
          <View className="concerns-section">
            <Text className="section-heading">当前户型关注点与化解参考</Text>
            {allIssues.length === 0 ? (
              <View className="concerns-empty">
                <Text>格局方正，暂无需特别关注的问题</Text>
              </View>
            ) : (
              allIssues.map((iss, i) => {
                const sev = SEVERITY_META[iss.severity] || SEVERITY_META["中"];
                return (
                  <View key={i} className={`concern-card ${sev.cls}`}>
                    <View className="concern-head">
                      <Text className="concern-title">
                        {iss.rooms.length > 0 ? iss.rooms.join("·") : iss.direction} · {iss.type}
                      </Text>
                      <View className={`sev-badge ${sev.cls}`}>
                        <Text>{iss.severity}</Text>
                      </View>
                    </View>
                    <Text className="concern-impact">{iss.impact}</Text>
                    {iss.remedies.length > 0 && (
                      <View className="concern-remedies">
                        <Text className="concern-remedies-label">化解参考</Text>
                        {iss.remedies.map((r, ri) => (
                          <View key={ri} className="concern-step">
                            <View className="concern-step-num">
                              <Text>{ri + 1}</Text>
                            </View>
                            <Text className="concern-step-text">{r}</Text>
                          </View>
                        ))}
                      </View>
                    )}
                  </View>
                );
              })
            )}
          </View>
        )}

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
                    const starInfo = p ? STAR_INFO[p.star] : undefined;
                    return (
                      <View
                        key={dir}
                        className={`palace-cell ${cls}`}
                        onClick={() => p && setPalaceDetail(p)}
                      >
                        <Text className="cell-dir">{dir}</Text>
                        <Text className="cell-star">{p?.star || ""}</Text>
                        {starInfo && <Text className="cell-brief">（{starInfo.brief}）</Text>}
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

        {/* ===== 吉位亮点 ===== */}
        {fa && fa.highlights.length > 0 && (
          <View className="lucky-section">
            <Text className="section-heading">吉位亮点</Text>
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
                  const lines = cardDataToLines(card.data);
                  return (
                    <View key={i} className="detail-card">
                      <Text className="detail-card-title">{card.title}</Text>
                      {lines.map((line, li) => (
                        <Text
                          key={li}
                          className={`detail-card-line ${line.bullet ? "is-bullet" : ""}`}
                        >
                          {line.text}
                        </Text>
                      ))}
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

        {/* ===== 分析依据与免责声明（统一置于页面底部） ===== */}
        <View className="footer-section">
          <View className="footer-block">
            <Text className="footer-title">分析依据</Text>
            <Text className="footer-line">本报告综合运用传统风水理气方法：</Text>
            <Text className="footer-line">· 八宅派《八宅明镜》《阳宅十书》——宅命吉凶方位（生气、天医、延年、伏位、祸害、六煞、五鬼、绝命）</Text>
            <Text className="footer-line">· 玄空飞星《沈氏玄空学》《宅运新案》——元运与流年飞星吉凶</Text>
            <Text className="footer-line">· 八字命理《三命通会》《渊海子平》《滴天髓》——个人喜忌与命卦推算</Text>
            <Text className="footer-line">· 形势派《宅经》《阳宅三要》——户型格局与缺角分析</Text>
          </View>
          <View className="footer-block">
            <Text className="footer-title">免责声明</Text>
            <Text className="footer-line">本报告结合您的八字喜忌、宅命吉凶方位以及玄空飞星，提供一份传统文化视角的居家参考，不包含任何绝对承诺，请理性看待。</Text>
          </View>
        </View>
      </ScrollView>

      {/* ===== 宫位详情弹层 ===== */}
      {palaceDetail && (
        <View className="palace-modal-mask" onClick={() => setPalaceDetail(null)}>
          <View className="palace-modal" onClick={(e) => e.stopPropagation()}>
            <View className="palace-modal-head">
              <Text className="palace-modal-title">
                {palaceDetail.direction} · {palaceDetail.star}位
              </Text>
              <View className={`palace-modal-tag ${palaceDetail.auspicious ? "good" : "bad"}`}>
                <Text>{palaceDetail.auspicious ? "吉位" : "凶位"}</Text>
              </View>
            </View>
            <Text className="palace-modal-brief">
              {STAR_INFO[palaceDetail.star]?.brief || ""}
            </Text>
            <Text className="palace-modal-detail">
              {STAR_INFO[palaceDetail.star]?.detail || ""}
            </Text>
            {palaceDetail.rooms.length > 0 && (
              <Text className="palace-modal-rooms">
                此方位房间：{palaceDetail.rooms.join("、")}
              </Text>
            )}
            <View className="palace-modal-close" onClick={() => setPalaceDetail(null)}>
              <Text>知道了</Text>
            </View>
          </View>
        </View>
      )}
    </View>
  );
}
