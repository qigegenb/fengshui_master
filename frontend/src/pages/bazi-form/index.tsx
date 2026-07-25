import { useState } from "react";
import { View, Text, Picker } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { api } from "../../services/api";
import { useStore } from "../../stores";
import "./index.scss";

const HOURS = ["子(23-1)", "丑(1-3)", "寅(3-5)", "卯(5-7)", "辰(7-9)", "巳(9-11)", "午(11-13)", "未(13-15)", "申(15-17)", "酉(17-19)", "戌(19-21)", "亥(21-23)"];
const HOUR_VALUES = [0, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21];

export default function BaziForm() {
  const { setBirthTime, setIsMale, setBaziResult } = useStore();
  const [date, setDate] = useState("1990-05-15");
  const [hourIdx, setHourIdx] = useState(7); // 未时
  const [male, setMale] = useState(true);
  const [loading, setLoading] = useState(false);

  const onSubmit = async () => {
    setLoading(true);
    const hour = HOUR_VALUES[hourIdx];
    const birthTime = `${date} ${String(hour).padStart(2, "0")}:00`;
    setBirthTime(birthTime);
    setIsMale(male);

    try {
      const result = await api.bazi({
        birth_time: birthTime,
        is_male: male,
        use_true_solar_time: false,
      });
      // 保存结果到 store，跳转
      setBaziResult(result);
      Taro.navigateTo({ url: "/pages/bazi-result/index" });
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const onDateChange = (e) => setDate(e.detail.value);
  const onHourChange = (e) => setHourIdx(Number(e.detail.value));

  return (
    <View className="bazi-form">
      <View className="form-section">
        <Text className="form-label">出生日期</Text>
        <Picker mode="date" value={date} onChange={onDateChange}>
          <View className="picker-value">{date}</View>
        </Picker>
      </View>

      <View className="form-section">
        <Text className="form-label">出生时辰</Text>
        <Picker mode="selector" range={HOURS} value={hourIdx} onChange={onHourChange}>
          <View className="picker-value">{HOURS[hourIdx]}</View>
        </Picker>
      </View>

      <View className="form-section">
        <Text className="form-label">性别</Text>
        <View className="gender-switch">
          <View
            className={`gender-btn ${male ? "active" : ""}`}
            onClick={() => setMale(true)}
          >
            男
          </View>
          <View
            className={`gender-btn ${!male ? "active" : ""}`}
            onClick={() => setMale(false)}
          >
            女
          </View>
        </View>
      </View>

      <View className="submit-btn" onClick={onSubmit}>
        <Text>{loading ? "排盘中..." : "开始排盘"}</Text>
      </View>
    </View>
  );
}
