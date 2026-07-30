/**
 * 姻缘 Hub 页 - 入口选择：合婚配对 / 姻缘时机
 */
import { View, Text } from "@tarojs/components";
import Taro from "@tarojs/taro";
import "./index.scss";

export default function MarriageHub() {
  const goCompatibility = () => Taro.navigateTo({ url: "/pages/compatibility-form/index" });
  const goTiming = () => Taro.navigateTo({ url: "/pages/marriage-form/index" });

  const options = [
    {
      icon: "婚",
      title: "合婚配对",
      desc: "双方八字五维匹配度评估",
      onClick: goCompatibility,
    },
    {
      icon: "缘",
      title: "姻缘时机",
      desc: "生辰推演最佳姻缘年份",
      onClick: goTiming,
    },
  ];

  return (
    <View className="hub-page">
      <View className="hub-header">
        <Text className="hub-title">选择姻缘类型</Text>
        <Text className="hub-sub">单人推演姻缘时机，双人合婚配对</Text>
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
