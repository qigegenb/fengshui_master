/**
 * 我的页 - 已购报告复看
 */

import { useState, useEffect } from "react";
import { View, Text } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { api } from "../../services/api";
import { useStore } from "../../stores";
import "./index.scss";

interface ReportItem {
  report_id: string;
  summary: { headline: string; score: number };
  created_at?: string;
}

export default function Profile() {
  const { reportId, reportData, setReport } = useStore();
  const [reportList, setReportList] = useState<ReportItem[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // 本地缓存中已存的报告直接展示
    if (reportId && reportData) {
      const data = reportData as { summary: { headline: string; score: number } };
      setReportList([
        {
          report_id: reportId,
          summary: data.summary,
        },
      ]);
    }
  }, [reportId, reportData]);

  const handleViewReport = async (id: string) => {
    setLoading(true);
    try {
      const data = await api.getReport(id);
      setReport(id, data);
      Taro.navigateTo({ url: "/pages/report/index" });
    } catch {
      Taro.showToast({ title: "报告已过期", icon: "none" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <View className="profile-page">
      <View className="profile-header">
        <View className="avatar-circle">
          <Text className="avatar-text">福</Text>
        </View>
        <Text className="profile-name">缘主</Text>
      </View>

      <View className="section-title">
        <Text>我的报告</Text>
      </View>

      {reportList.length === 0 ? (
        <View className="empty-state">
          <Text className="empty-icon">📜</Text>
          <Text className="empty-text">暂无报告</Text>
          <Text className="empty-tip">生成您的第一份风水报告</Text>
          <View
            className="empty-btn"
            onClick={() => Taro.navigateTo({ url: "/pages/bazi-form/index" })}
          >
            <Text>开始测算</Text>
          </View>
        </View>
      ) : (
        <View className="report-list">
          {reportList.map((item) => (
            <View
              key={item.report_id}
              className="report-item"
              onClick={() => !loading && handleViewReport(item.report_id)}
            >
              <View className="report-score-ring">
                <Text className="score-num">{item.summary.score}</Text>
                <Text className="score-label">评分</Text>
              </View>
              <View className="report-info">
                <Text className="report-headline">{item.summary.headline}</Text>
                <Text className="report-id">编号: {item.report_id}</Text>
              </View>
              <Text className="report-arrow">→</Text>
            </View>
          ))}
        </View>
      )}

      <View className="about-section">
        <Text className="about-title">关于</Text>
        <View className="about-item">
          <Text>版本</Text>
          <Text className="about-value">v1.0.0</Text>
        </View>
        <View className="about-item">
          <Text>客服</Text>
          <Text className="about-value">联系大师</Text>
        </View>
      </View>
    </View>
  );
}
