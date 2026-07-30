import { PropsWithChildren } from "react";
import Taro, { useLaunch } from "@tarojs/taro";
import { api } from "./services/api";
import "./app.scss";

function App({ children }: PropsWithChildren<unknown>) {
  useLaunch(() => {
    console.log("风生水起小程序启动");
    silentLogin();
    // 开启右上角分享菜单（转发好友 + 朋友圈），不支持的端静默降级
    // Taro 类型定义滞后于微信官方（menus 参数真实存在），用 any 绕过
    try {
      Taro.showShareMenu({
        menus: ["shareAppMessage", "shareTimeline"],
      } as any).catch(() => {});
    } catch (e) {
      // tt/xhs 端忽略
    }
  });

  return children;
}

/** 静默登录：获取 openid 存入本地，后续接口携带 */
async function silentLogin() {
  try {
    // 已有缓存则跳过
    if (Taro.getStorageSync("openid")) return;
    const { code } = await Taro.login();
    const platform = process.env.TARO_ENV === "tt" ? "tt" : "weapp";
    const user = await api.login({ platform, code });
    Taro.setStorageSync("openid", user.openid);
  } catch (e) {
    console.warn("静默登录失败(不影响使用):", e);
  }
}

export default App;
