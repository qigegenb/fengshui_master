import { useState } from "react";
import { View, Text, Picker } from "@tarojs/components";
import Taro from "@tarojs/taro";
import "./index.scss";

const HOURS = ["子(23-1)", "丑(1-3)", "寅(3-5)", "卯(5-7)", "辰(7-9)", "巳(9-11)", "午(11-13)", "未(13-15)", "申(15-17)", "酉(17-19)", "戌(19-21)", "亥(21-23)"];
const HOUR_VALUES = [0, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21];

export default function MarriageForm() {
  const [date, setDate] = useState("1995-05-15");
  const [hourIdx, setHourIdx] = useState(7); // 未时
  const [male, setMale] = useState(true);

  const onSubmit = () => {
    const hour = HOUR_VALUES[hourIdx];
    const birthTime = `${date} ${String(hour).padStart(2, "0")}:00`;
    Taro.navigateTo({
      url: `/pages/marriage-result/index?birth=${encodeURIComponent(birthTime)}&male=${male ? "1" : "0"}`,
    });
  };

  const onDateChange = (e) => setDate(e.detail.value);
  const onHourChange = (e) => setHourIdx(Number(e.detail.value));

  return (
    <View className="marriage-form-page">
      <View className="page-intro">
        <Text className="intro-title">姻缘时机推演</Text>
        <Text className="intro-desc">输入生辰与性别，结合八字配偶星、配偶宫与流年神煞，推演未来最有结婚机缘的年份。</Text>
      </View>

      <View className="form-card">
        <View className="form-item">
          <Text className="label">出生日期</Text>
          <Picker mode="date" value={date} onChange={onDateChange}>
            <View className="picker">{date}</View>
          </Picker>
        </View>

        <View className="form-item">
          <Text className="label">出生时辰</Text>
          <Picker mode="selector" range={HOURS} value={hourIdx} onChange={onHourChange}>
            <View className="picker">{HOURS[hourIdx]}</View>
          </Picker>
        </View>

        <View className="form-item">
          <Text className="label">性别</Text>
          <View className="gender-switch">
            <View className={`gender-btn ${male ? "active" : ""}`} onClick={() => setMale(true)}>男</View>
            <View className={`gender-btn ${!male ? "active" : ""}`} onClick={() => setMale(false)}>女</View>
          </View>
        </View>
      </View>

      <View className="submit-btn" onClick={onSubmit}>
        <Text>开始推演姻缘</Text>
      </View>
    </View>
  );
}
