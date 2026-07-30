import { View, Text, Input, Picker } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { useState } from "react";
import "./index.scss";

export default function CompatibilityForm() {
  const [maleTime, setMaleTime] = useState("1990-01-01 12:00");
  const [femaleTime, setFemaleTime] = useState("1992-01-01 12:00");

  const handleSubmit = () => {
    if (!maleTime || !femaleTime) {
      Taro.showToast({ title: "请填写双方生辰", icon: "none" });
      return;
    }
    Taro.navigateTo({
      url: `/pages/compatibility-result/index?male=${encodeURIComponent(maleTime)}&female=${encodeURIComponent(femaleTime)}`,
    });
  };

  return (
    <View className="compat-form-page">
      <View className="form-card">
        <Text className="card-title">男方信息</Text>
        <View className="form-item">
          <Text className="label">出生时间</Text>
          <Input className="input" value={maleTime} onInput={(e) => setMaleTime(e.detail.value)} placeholder="格式：1990-01-01 12:00" />
        </View>
      </View>

      <View className="form-card">
        <Text className="card-title">女方信息</Text>
        <View className="form-item">
          <Text className="label">出生时间</Text>
          <Input className="input" value={femaleTime} onInput={(e) => setFemaleTime(e.detail.value)} placeholder="格式：1992-01-01 12:00" />
        </View>
      </View>

      <View className="submit-btn" onClick={handleSubmit}>
        <Text>开始配对</Text>
      </View>
    </View>
  );
}
