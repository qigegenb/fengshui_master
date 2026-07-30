/**
 * 运势 Hub 页 - 入口选择：每日运势 / 流年运势
 */
import { View, Text } from "@tarojs/components";
import Taro from "@tarojs/taro";
import "./index.scss";

export default function FortuneHub() {
  const goDaily = () => Taro.navigateTo({ url: "/pages/fortune/index" });
  const goAnnual = () => Taro.navigateTo({ url: "/pages/fortune-annual/index" });

  const options = [
    {
      icon: "日",
      title: "每日运势",
      desc: "今日宜忌 · 四维评分 · 幸运指南",
      onClick: goDaily,
    },
    {
      icon: "年",
      title: "流年运势",
      desc: "逐月分析 · 太岁预警 · 化解建议",
      onClick: goAnnual,
    },
  ];

  return (
    <View className="hub-page">
      <View className="hub-header">
        <Text className="hub-title">选择运势类型</Text>
        <Text className="hub-sub">基于八字命盘，推演不同时间维度的运势</Text>
      </View>

      <View className="hub-cards">
        {options.map((opt) => (
          <View className="hub-card" key={opt.title} onClick={opt.onClick}>
            <View className="hub-card-icon">{opt.icon}</View>
            <View className="hub-card-body">
              <Text className="hub-card-title">{opt.title}</Text>
              <Text className="hub-card-desc">{opt.desc}</Text>
            </View>
            <Text className="hub-card-arrow">›</Text>
          </View>
        ))}
      </View>
    </View>
  );
}
