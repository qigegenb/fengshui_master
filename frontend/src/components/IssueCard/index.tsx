/**
 * 问题与化解卡组件
 */

import { View, Text } from "@tarojs/components";
import "./index.scss";

export interface IssueData {
  name: string;
  severity: "轻" | "中" | "重";
  impact: string;
  remedy: string;
  rule?: string;
  product_link?: string | null;
}

interface IssueCardProps {
  issue: IssueData;
}

const SEVERITY_CLASS: Record<string, string> = {
  "轻": "sev-light",
  "中": "sev-medium",
  "重": "sev-heavy",
};

export default function IssueCard({ issue }: IssueCardProps) {
  return (
    <View className={`issue-card ${SEVERITY_CLASS[issue.severity] || ""}`}>
      <View className="issue-header">
        <Text className="issue-name">{issue.name}</Text>
        <View className={`severity-badge ${SEVERITY_CLASS[issue.severity] || ""}`}>
          <Text>{issue.severity}</Text>
        </View>
      </View>
      <View className="issue-body">
        <View className="issue-row">
          <Text className="row-label">影响</Text>
          <Text className="row-value">{issue.impact}</Text>
        </View>
        <View className="issue-row">
          <Text className="row-label">化解</Text>
          <Text className="row-value remedy">{issue.remedy}</Text>
        </View>
        {issue.rule && (
          <View className="issue-rule">
            <Text className="rule-tag">规则: {issue.rule}</Text>
          </View>
        )}
      </View>
    </View>
  );
}
