/**
 * 首页 - 品牌区 + 今日运势卡 + 核心CTA + 免费工具网格 + 深度服务
 * 首屏即见全部免费功能，层级清晰，无需下拉
 */

import { View, Text } from "@tarojs/components";
import Taro from "@tarojs/taro";
import DailyFortuneCard from "../../components/DailyFortuneCard";
import "./index.scss";

export default function Index() {
  const goBazi = () => Taro.navigateTo({ url: "/pages/bazi-form/index" });
  const goFloor = () => Taro.navigateTo({ url: "/pages/floor-upload/index" });
  const goProfile = () => Taro.navigateTo({ url: "/pages/profile/index" });
  const goFortuneHub = () => Taro.navigateTo({ url: "/pages/fortune-hub/index" });
  const goMarriageHub = () => Taro.navigateTo({ url: "/pages/marriage-hub/index" });
  const goDateSelection = () => Taro.navigateTo({ url: "/pages/date-selection/index" });
  const goNaming = () => Taro.navigateTo({ url: "/pages/naming/index" });
  const goChat = () => Taro.navigateTo({ url: "/pages/chat/index" });
  const goReportDetailed = () => Taro.navigateTo({ url: "/pages/report-detailed/index" });

  // 免费工具（5项，3+2 网格）
  const freeTools = [
    { icon: "运", title: "运势推演", desc: "今日/流年", onClick: goFortuneHub },
    { icon: "缘", title: "姻缘测算", desc: "配对/时机", onClick: goMarriageHub },
    { icon: "吉", title: "择日选吉", desc: "搬家开业", onClick: goDateSelection },
    { icon: "名", title: "姓名测算", desc: "五格剖象", onClick: goNaming },
    { icon: "问", title: "AI风水师", desc: "智能问答", onClick: goChat },
  ];

  return (
    <View className="index">
      {/* 品牌区 + 双太极 */}
      <View className="hero">
        <View className="taiji-deco taiji-left">
          <View className="td-half td-top" />
          <View className="td-half td-bottom" />
          <View className="td-eye td-dark" />
          <View className="td-eye td-light" />
        </View>
        <View className="hero-text">
          <Text className="hero-title">风生水起</Text>
          <Text className="hero-subtitle">知命识宅 · AI智能解读</Text>
        </View>
        <View className="taiji-deco taiji-right">
          <View className="td-half td-top" />
          <View className="td-half td-bottom" />
          <View className="td-eye td-dark" />
          <View className="td-eye td-light" />
        </View>
      </View>

      {/* 今日运势卡（留存钩子：评分 + 宜忌，点击进详情） */}
      <DailyFortuneCard />

      {/* 核心行动：八字排盘（全部功能的入口） */}
      <View className="cta-wrap">
        <View className="primary-cta" onClick={goBazi}>
          <Text className="cta-main">八字排盘</Text>
          <Text className="cta-sub">免费测算 · 3分钟看懂性格与运势</Text>
        </View>
      </View>

      {/* 免费工具 */}
      <View className="section">
        <View className="section-title">
          <View className="title-bar" />
          <Text>免费工具</Text>
        </View>
        <View className="grid">
          {freeTools.map((tool) => (
            <View className="grid-card" key={tool.title} onClick={tool.onClick}>
              <View className="grid-icon">{tool.icon}</View>
              <Text className="grid-title">{tool.title}</Text>
            </View>
          ))}
        </View>
      </View>

      {/* 深度服务（付费） */}
      <View className="section">
        <View className="section-title">
          <View className="title-bar" />
          <Text>深度服务</Text>
        </View>
        <View className="premium-card" onClick={goReportDetailed}>
          <View className="premium-icon">批</View>
          <View className="premium-content">
            <Text className="premium-title">年度详批</Text>
            <Text className="premium-desc">格局判定 · 用神分析 · 大运详批</Text>
          </View>
          <Text className="premium-price">¥9.9</Text>
        </View>
        <View className="premium-card" onClick={goFloor}>
          <View className="premium-icon">宅</View>
          <View className="premium-content">
            <Text className="premium-title">户型风水分析</Text>
            <Text className="premium-desc">逐房间吉凶分析 + 化解方案</Text>
          </View>
          <Text className="premium-price">¥9.9</Text>
        </View>
      </View>

      {/* 我的报告（弱化入口） */}
      <View className="profile-entry" onClick={goProfile}>
        <Text className="profile-text">我的报告</Text>
        <Text className="profile-arrow">›</Text>
      </View>
    </View>
  );
}
