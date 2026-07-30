import { View, Text } from "@tarojs/components";
import Taro, { useLoad } from "@tarojs/taro";
import { useState } from "react";
import { api } from "../../services/api";
import type { DateSelectionResponse } from "../../services/types";
import { useShare } from "../../hooks/useShare";
import TaijiLoader from "../../components/TaijiLoader";
import "./index.scss";

const EVENT_TYPES = ["搬家", "开业", "婚嫁", "动土", "出行", "祈福", "纳财", "安床"];

export default function DateSelection() {
  const [eventType, setEventType] = useState("搬家");
  const [data, setData] = useState<DateSelectionResponse | null>(null);
  const [loading, setLoading] = useState(false);

  // 接通转发/朋友圈分享
  useShare(() => {
    const best = data?.recommended_dates?.[0];
    return {
      title: best
        ? `${eventType}吉日推荐：最近吉日 ${best.date}`
        : `择日选吉 · ${eventType}吉日速查`,
      path: "/pages/date-selection/index",
    };
  });

  useLoad(() => { loadData("搬家"); });

  const loadData = async (type: string) => {
    setLoading(true);
    try {
      const birthTime = Taro.getStorageSync("birth_time") || "1990-01-01 12:00";
      const isMale = Taro.getStorageSync("is_male") !== false;
      const result = await api.dateSelection({ birth_time: birthTime, is_male: isMale, event_type: type });
      setData(result);
    } catch (err) {
      Taro.showToast({ title: "加载失败", icon: "none" });
    } finally {
      setLoading(false);
    }
  };

  const handleEventChange = (type: string) => {
    setEventType(type);
    loadData(type);
  };

  return (
    <View className="date-page">
      <View className="event-selector">
        {EVENT_TYPES.map((type) => (
          <View key={type} className={`event-btn ${eventType === type ? "active" : ""}`} onClick={() => handleEventChange(type)}>
            <Text>{type}</Text>
          </View>
        ))}
      </View>

      {loading ? (
        <View className="loading">
          <TaijiLoader text="吉日推演中..." />
        </View>
      ) : data ? (
        <>
          <Text style={{ color: "rgba(255,255,255,0.7)", fontSize: "24px", marginBottom: "16px", display: "block" }}>
            {data.event_advice}
          </Text>
          {data.recommended_dates.map((d, i) => (
            <View className="date-card" key={i}>
              <View className="date-header">
                <View className="date-info">
                  <Text className="date">{d.date} {d.weekday}</Text>
                  <Text className="ganzhi">{d.ganzhi} {d.jianxing}日</Text>
                </View>
                <Text className="score">{d.score}</Text>
              </View>
              <View className="yiji">
                <Text className="yi">宜：{d.yi.join("、")}</Text>
                {d.ji.length > 0 && <Text className="ji">忌：{d.ji.join("、")}</Text>}
              </View>
              {d.reasons.length > 0 && <Text className="reasons">{d.reasons.join("；")}</Text>}
            </View>
          ))}
        </>
      ) : null}
    </View>
  );
}
