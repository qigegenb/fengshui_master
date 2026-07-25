import { View, Text } from "@tarojs/components";
import Taro from "@tarojs/taro";
import "./index.scss";

export default function Index() {
  const goBazi = () => Taro.navigateTo({ url: "/pages/bazi-form/index" });
  const goFloor = () => Taro.navigateTo({ url: "/pages/floor-upload/index" });
  const goProfile = () => Taro.navigateTo({ url: "/pages/profile/index" });

  return (
    <View className="index">
      <View className="banner">
        <Text className="banner-title">风水大师</Text>
        <Text className="banner-subtitle">传统文化参考 · AI智能解读</Text>
      </View>

      <View className="card-container">
        <View className="entry-card" onClick={goBazi}>
          <View className="card-icon">命</View>
          <View className="card-content">
            <Text className="card-title">八字命理</Text>
            <Text className="card-desc">排盘分析，日主旺衰，十神大运</Text>
          </View>
          <Text className="card-tag">免费</Text>
        </View>

        <View className="entry-card" onClick={goFloor}>
          <View className="card-icon">宅</View>
          <View className="card-content">
            <Text className="card-title">户型风水</Text>
            <Text className="card-desc">上传户型图，AI识别缺角煞气</Text>
          </View>
          <Text className="card-tag paid">¥29.9</Text>
        </View>

        <View className="entry-card" onClick={goProfile}>
          <View className="card-icon">我</View>
          <View className="card-content">
            <Text className="card-title">我的报告</Text>
            <Text className="card-desc">查看已购风水报告</Text>
          </View>
        </View>
      </View>
    </View>
  );
}
