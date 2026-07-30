/**
 * 分享海报组件
 * Canvas(type=2d) 真绘制 → canvasToTempFilePath → saveImageToPhotosAlbum
 * 小程序无 html2canvas、View 不支持长按保存，必须 Canvas 画
 * 本期不含小程序码（小程序未上线），底部放文字引流
 */

import { Canvas, View, Text } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { useEffect, useRef } from "react";
import "./index.scss";

export interface SharePosterProps {
  visible: boolean;
  /** 卡片标题，如 今日运势 / 年度详批 */
  title: string;
  /** 副标题，如 2026-07-30 · 甲子日 */
  subtitle?: string;
  /** 主评分（0-100） */
  score: number;
  /** 评分标签，如 今日运势评分 */
  scoreLabel?: string;
  /** 关键词行，最多展示 4 条 */
  keywords?: string[];
  /** 一句话点评 */
  comment?: string;
  onClose: () => void;
}

// 画布逻辑尺寸（CSS px，绘制时按 dpr 放大）
const W = 320;
const H = 460;

export default function SharePoster(props: SharePosterProps) {
  const { visible, title, subtitle, score, scoreLabel, keywords, comment, onClose } = props;
  // 随机 canvasId 防多实例冲突；Taro4 渲染架构下节点挂在页面树上，默认页面作用域即可查询
  const canvasId = useRef(`poster-${Math.random().toString(36).slice(2, 8)}`);

  useEffect(() => {
    if (!visible) return;
    // 等 Canvas 挂载完成后再绘制
    const timer = setTimeout(drawPoster, 120);
    return () => clearTimeout(timer);
  }, [visible]);

  const drawPoster = () => {
    Taro.createSelectorQuery()
      .select(`#${canvasId.current}`)
      .fields({ node: true, size: true })
      .exec((res) => {
        const node = res?.[0]?.node;
        if (!node) {
          Taro.showToast({ title: "当前版本不支持海报", icon: "none" });
          return;
        }
        const canvas = node;
        const ctx = canvas.getContext("2d");
        const dpr = Taro.getSystemInfoSync().pixelRatio || 2;
        canvas.width = W * dpr;
        canvas.height = H * dpr;
        ctx.scale(dpr, dpr);

        // ===== 背景 =====
        ctx.fillStyle = "#1a1a2e";
        roundRect(ctx, 0, 0, W, H, 12);
        ctx.fill();

        // 顶部金色装饰条
        ctx.fillStyle = "#d4a055";
        roundRect(ctx, 0, 0, W, 4, 2);
        ctx.fill();

        // 边框
        ctx.strokeStyle = "rgba(212,160,85,0.5)";
        ctx.lineWidth = 1;
        roundRect(ctx, 8, 8, W - 16, H - 16, 10);
        ctx.stroke();

        // ===== 品牌 =====
        ctx.textAlign = "center";
        ctx.fillStyle = "#d4a055";
        ctx.font = "bold 17px sans-serif";
        ctx.fillText("风生水起", W / 2, 46);

        ctx.fillStyle = "rgba(255,255,255,0.55)";
        ctx.font = "10px sans-serif";
        ctx.fillText("知命识宅 · AI 智能解读", W / 2, 64);

        // 分隔线
        ctx.strokeStyle = "rgba(212,160,85,0.35)";
        ctx.beginPath();
        ctx.moveTo(60, 82);
        ctx.lineTo(W - 60, 82);
        ctx.stroke();

        // ===== 标题区 =====
        ctx.fillStyle = "#ffffff";
        ctx.font = "bold 19px sans-serif";
        ctx.fillText(title, W / 2, 112);
        if (subtitle) {
          ctx.fillStyle = "rgba(255,255,255,0.6)";
          ctx.font = "11px sans-serif";
          ctx.fillText(subtitle, W / 2, 132);
        }

        // ===== 评分 =====
        const scoreColor =
          score >= 80 ? "#ffd700" : score >= 60 ? "#90ee90" : score >= 40 ? "#87ceeb" : "#ff6b6b";
        ctx.fillStyle = scoreColor;
        ctx.font = "bold 64px sans-serif";
        ctx.fillText(String(score), W / 2, 218);
        ctx.fillStyle = "rgba(255,255,255,0.55)";
        ctx.font = "10px sans-serif";
        ctx.fillText(scoreLabel || "综合评分", W / 2, 240);

        // ===== 关键词 =====
        let y = 276;
        ctx.font = "12px sans-serif";
        (keywords || []).slice(0, 4).forEach((kw) => {
          const text = String(kw);
          const w = ctx.measureText(text).width + 24;
          ctx.fillStyle = "rgba(212,160,85,0.14)";
          roundRect(ctx, (W - w) / 2, y - 13, w, 22, 11);
          ctx.fill();
          ctx.fillStyle = "#d4a055";
          ctx.fillText(text, W / 2, y + 2);
          y += 30;
        });

        // ===== 点评 =====
        if (comment) {
          ctx.fillStyle = "rgba(255,255,255,0.75)";
          ctx.font = "11px sans-serif";
          const short = comment.length > 34 ? `${comment.slice(0, 34)}…` : comment;
          ctx.fillText(short, W / 2, Math.min(y + 16, H - 66));
        }

        // ===== 底部引流 =====
        ctx.strokeStyle = "rgba(212,160,85,0.35)";
        ctx.beginPath();
        ctx.moveTo(60, H - 52);
        ctx.lineTo(W - 60, H - 52);
        ctx.stroke();
        ctx.fillStyle = "rgba(255,255,255,0.5)";
        ctx.font = "10px sans-serif";
        ctx.fillText("微信搜索「风生水起」小程序", W / 2, H - 32);
        ctx.fillText("测测你的运势", W / 2, H - 16);
      });
  };

  const savePoster = () => {
    Taro.createSelectorQuery()
      .select(`#${canvasId.current}`)
      .fields({ node: true })
      .exec((res) => {
        const node = res?.[0]?.node;
        if (!node) return;
        Taro.canvasToTempFilePath({
          canvas: node,
          success: (r) => {
            Taro.saveImageToPhotosAlbum({
              filePath: r.tempFilePath,
              success: () => Taro.showToast({ title: "已保存到相册", icon: "success" }),
              fail: (err) => {
                if (err.errMsg?.includes("auth")) {
                  Taro.showToast({ title: "请授权保存相册权限", icon: "none" });
                } else {
                  Taro.showToast({ title: "保存失败", icon: "none" });
                }
              },
            });
          },
          fail: () => Taro.showToast({ title: "海报生成失败", icon: "none" }),
        });
      });
  };

  if (!visible) return null;

  return (
    <View className="share-poster-overlay" onClick={onClose}>
      <View className="share-poster-modal" onClick={(e) => e.stopPropagation()}>
        <Canvas
          type="2d"
          id={canvasId.current}
          className="share-poster-canvas"
          style={{ width: `${W}px`, height: `${H}px` }}
        />
        <View className="share-poster-btns">
          <View className="sp-btn sp-btn-primary" onClick={savePoster}>
            <Text>保存到相册</Text>
          </View>
          <View className="sp-btn" onClick={onClose}>
            <Text>关闭</Text>
          </View>
        </View>
      </View>
    </View>
  );
}

/** 圆角矩形路径 */
function roundRect(
  ctx: any,
  x: number,
  y: number,
  w: number,
  h: number,
  r: number
) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}
