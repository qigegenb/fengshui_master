/**
 * 太极加载组件 - 纯 CSS 太极图旋转动画（微信小程序不支持 SVG）
 * 用于推演/分析等耗时操作的加载态
 *
 * size: lg = 整页加载（160px 太极 + 光晕 + 轨道环 + 文案）
 *       sm = 内联加载（48px 太极，无光晕/轨道/文案，用于聊天气泡等）
 */

import { View, Text } from "@tarojs/components";
import "./index.scss";

interface TaijiLoaderProps {
  text?: string;
  subText?: string;
  size?: "lg" | "sm";
}

export default function TaijiLoader({ text, subText, size = "lg" }: TaijiLoaderProps) {
  return (
    <View className={`taiji-loader ${size}`}>
      <View className="taiji-stage">
        {size === "lg" && <View className="taiji-glow" />}
        {size === "lg" && <View className="taiji-orbit" />}
        <View className="taiji">
          <View className="taiji-half top" />
          <View className="taiji-half bottom" />
          <View className="taiji-eye dark" />
          <View className="taiji-eye light" />
        </View>
      </View>
      {size === "lg" && text && <Text className="taiji-text">{text}</Text>}
      {size === "lg" && subText && <Text className="taiji-sub">{subText}</Text>}
    </View>
  );
}
