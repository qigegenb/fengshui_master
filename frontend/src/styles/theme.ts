/**
 * 主题 token 定义 - 水墨/暗金设计系统
 * 统一在 app.scss :root 中声明 CSS 变量，此处做 TS 层映射
 */

export const theme = {
  // 主色
  primary: "#1a1a2e",
  accent: "#d4a055",
  accentDark: "#b8851e",

  // 背景
  bg: "#0f0f1a",
  card: "#1e1e2f",

  // 文字
  text: "#e0d6c6",
  textSecondary: "#8a8a9a",

  // 语义色
  success: "#4a9d5f",
  danger: "#c44d4d",
  warning: "#f59e0b",

  // 边框
  border: "#2a2a3e",

  // 吉凶色
  auspicious: "#4a9d5f",
  inauspicious: "#c44d4d",
  neutral: "#d4a055",

  // 间距节奏 (4px 基准)
  spaceXs: 8,
  spaceSm: 12,
  spaceMd: 16,
  spaceLg: 24,
  spaceXl: 32,
  space2xl: 40,
  space3xl: 48,

  // 圆角节奏
  radiusSm: 12,
  radiusMd: 16,
  radiusLg: 20,
  radiusXl: 24,
  radius2xl: 32,
  radiusFull: 999,

  // 阴影
  shadowCard: "0 2px 12px rgba(0, 0, 0, 0.25)",
  shadowAccent: "0 8px 24px rgba(212, 160, 85, 0.28)",
  shadowGlow: "0 0 18px rgba(212, 160, 85, 0.45)",
} as const;

export type ThemeKey = keyof typeof theme;
