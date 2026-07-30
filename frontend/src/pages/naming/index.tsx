import { View, Text, Input } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { useState } from "react";
import { api } from "../../services/api";
import type { NamingAnalyzeResponse } from "../../services/types";
import { useShare } from "../../hooks/useShare";
import "./index.scss";

export default function Naming() {
  const [surname, setSurname] = useState("");
  const [givenName, setGivenName] = useState("");
  const [result, setResult] = useState<NamingAnalyzeResponse | null>(null);
  const [loading, setLoading] = useState(false);

  // 接通转发/朋友圈分享
  useShare(() => ({
    title: result
      ? `「${result.name}」姓名测算${result.total_score}分，你的名字多少分`
      : "姓名测算 · 五格剖象看名字吉凶",
    path: "/pages/naming/index",
  }));

  const handleAnalyze = async () => {
    if (!surname || !givenName) {
      Taro.showToast({ title: "请输入姓名", icon: "none" });
      return;
    }
    setLoading(true);
    try {
      const birthTime = Taro.getStorageSync("birth_time") || undefined;
      const res = await api.namingAnalyze({ surname, given_name: givenName, birth_time: birthTime });
      setResult(res);
    } catch (err) {
      Taro.showToast({ title: "分析失败", icon: "none" });
    } finally {
      setLoading(false);
    }
  };

  const getJxClass = (jx: string) => {
    if (jx === "吉") return "ji";
    if (jx === "凶") return "xiong";
    return "banji";
  };

  return (
    <View className="naming-page">
      <View className="form-card">
        <Text className="card-title">姓名测算</Text>
        <View className="form-row">
          <View className="form-item">
            <Text className="label">姓氏</Text>
            <Input className="input" value={surname} onInput={(e) => setSurname(e.detail.value)} placeholder="王" />
          </View>
          <View className="form-item">
            <Text className="label">名字</Text>
            <Input className="input" value={givenName} onInput={(e) => setGivenName(e.detail.value)} placeholder="明华" />
          </View>
        </View>
      </View>

      <View className="submit-btn" onClick={handleAnalyze}>
        <Text>{loading ? "分析中..." : "开始测算"}</Text>
      </View>

      {result && (
        <View className="result-card">
          <Text className="card-title">{result.name} 姓名分析</Text>
          <View className="score-row">
            <Text className="score">{result.total_score}</Text>
            <Text className="level">{result.evaluation.level}</Text>
          </View>

          <View className="wuge-grid">
            {(["tiange", "renge", "dige", "waige", "zonge"] as const).map((key) => (
              <View className="wuge-item" key={key}>
                <Text className="wuge-name">{{ tiange: "天格", renge: "人格", dige: "地格", waige: "外格", zonge: "总格" }[key]}</Text>
                <Text className="wuge-num">{result.wuge[key].number}</Text>
                <Text className={`wuge-jx ${getJxClass(result.wuge[key].jixiong)}`}>{result.wuge[key].jixiong}</Text>
              </View>
            ))}
          </View>

          <View className="sancai">
            <Text className="config">三才：{result.sancai.configuration}</Text>
            <Text className="desc">{result.sancai.description}</Text>
          </View>

          <View className="evaluation">
            {result.evaluation.strengths.map((s, i) => <Text className="eval-item" key={`s${i}`}>{s}</Text>)}
            {result.evaluation.weaknesses.map((w, i) => <Text className="eval-item" key={`w${i}`}>{w}</Text>)}
          </View>
        </View>
      )}
    </View>
  );
}
