/**
 * 页面分享 hook
 * 接通原生转发（好友/群）与朋友圈分享，三端安全降级：
 * - useShareAppMessage: weapp / tt / xhs 通用
 * - useShareTimeline: 仅 weapp 有朋友圈，其余端 Taro 自动空操作
 */

import { useShareAppMessage, useShareTimeline } from "@tarojs/taro";

export interface ShareOptions {
  /** 分享标题（建议 28 字内） */
  title: string;
  /** 分享路径（含参数，朋友圈回调忽略 path） */
  path: string;
  /** 分享图，缺省用当前页面截图 */
  imageUrl?: string;
}

/**
 * 在页面组件顶层调用。传函数可按最新状态动态生成标题（结果异步返回的场景）。
 *
 * 示例：useShare(() => ({ title: `今日运势${data.score}分`, path: "/pages/fortune/index" }))
 */
export function useShare(options: ShareOptions | (() => ShareOptions)) {
  const resolve = () => (typeof options === "function" ? options() : options);

  useShareAppMessage(() => {
    const { title, path, imageUrl } = resolve();
    return { title, path, ...(imageUrl ? { imageUrl } : {}) };
  });

  useShareTimeline(() => {
    const { title, imageUrl } = resolve();
    return { title, ...(imageUrl ? { imageUrl } : {}) };
  });
}
