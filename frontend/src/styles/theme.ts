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
} as const;

export type ThemeKey = keyof typeof theme;
