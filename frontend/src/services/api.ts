/**
 * API 请求封装
 * 统一拦截器 (API Key、错误、loading)
 * 基于后端 OpenAPI 生成的 types.ts 做端到端类型链
 */

import Taro from "@tarojs/taro";
import type {
  HealthResponse,
  BaZiRequest,
  BaZiResponse,
  FloorPlanResponse,
  FloorPlanCorrectRequest,
  ReportRequest,
  ReportResponse,
  AskResponse,
  // 新增类型
  FortuneDailyRequest,
  FortuneDailyResponse,
  FortuneAnnualRequest,
  FortuneAnnualResponse,
  CompatibilityRequest,
  CompatibilityResponse,
  DateSelectionRequest,
  DateSelectionResponse,
  NamingAnalyzeRequest,
  NamingAnalyzeResponse,
  NamingSuggestRequest,
  NamingSuggestResponse,
  DetailedReportRequest,
  DetailedReportResponse,
  MarriageTimingRequest,
  MarriageTimingResponse,
  ChatRequest,
  ChatResponse,
  CardGenerateRequest,
  CardGenerateResponse,
  LoginRequest,
  LoginResponse,
  UserReportsResponse,
} from "./types";

// 后端地址：开发时使用本机局域网 IP，避免微信小程序模拟器访问不到 localhost
// 如需修改，在项目根目录创建/编辑 .env 文件：TARO_APP_BASE_URL=http://你的IP:8000/api/v1
const BASE_URL = process.env.TARO_APP_BASE_URL || "http://localhost:8000/api/v1";
// API Key 构建时经 TARO_APP_API_KEY 注入（frontend/.env，git 忽略），缺省回退开发 key
const API_KEY = process.env.TARO_APP_API_KEY || "dev-key-1";

interface RequestOptions {
  url: string;
  method: "GET" | "POST";
  data?: Record<string, unknown>;
  header?: Record<string, string>;
}

export async function request<T = unknown>(options: RequestOptions): Promise<T> {
  const { url, method, data, header } = options;

  try {
    const res = await Taro.request({
      url: `${BASE_URL}${url}`,
      method,
      data,
      header: {
        "Content-Type": "application/json",
        "X-API-Key": API_KEY,
        ...header,
      },
    });

    if (res.statusCode >= 200 && res.statusCode < 300) {
      return res.data as T;
    }

    throw new Error(res.data?.detail || `HTTP ${res.statusCode}`);
  } catch (err) {
    Taro.showToast({
      title: "网络请求失败",
      icon: "none",
    });
    throw err;
  }
}

// === API 接口 ===

export const api = {
  // 健康检查
  health: () => request<HealthResponse>({ url: "/health", method: "GET" }),

  // 八字盘
  bazi: (data: BaZiRequest) =>
    request<BaZiResponse>({ url: "/bazi", method: "POST", data }),

  // 户型图识别
  floorPlan: (filePath: string, doorDirection: string) =>
    new Promise<FloorPlanResponse>((resolve, reject) => {
      Taro.uploadFile({
        url: `${BASE_URL}/floor-plan`,
        filePath,
        name: "image",
        formData: { door_direction: doorDirection },
        header: { "X-API-Key": API_KEY },
        success: (res) => {
          if (res.statusCode >= 200 && res.statusCode < 300) {
            resolve(JSON.parse(res.data) as FloorPlanResponse);
          } else {
            reject(new Error(res.data));
          }
        },
        fail: (err: any) => {
          console.error("uploadFile fail:", err);
          reject(err);
        },
      });
    }),

  // 户型图校正
  floorPlanCorrect: (data: FloorPlanCorrectRequest) =>
    request<FloorPlanResponse>({ url: "/floor-plan/correct", method: "POST", data: data as unknown as Record<string, unknown> }),

  // 报告
  report: (data: ReportRequest) =>
    request<ReportResponse>({ url: "/report", method: "POST", data: data as unknown as Record<string, unknown> }),

  // 追问
  ask: (reportId: string, question: string) =>
    request<AskResponse>({
      url: `/report/${reportId}/ask`,
      method: "POST",
      data: { question },
    }),

  // 获取报告
  getReport: (reportId: string) =>
    request<ReportResponse>({ url: `/report/${reportId}`, method: "GET" }),

  // === 新增 API ===

  // 每日运势
  fortuneDaily: (data: FortuneDailyRequest) =>
    request<FortuneDailyResponse>({ url: "/fortune/daily", method: "POST", data: data as unknown as Record<string, unknown> }),

  // 流年运势
  fortuneAnnual: (data: FortuneAnnualRequest) =>
    request<FortuneAnnualResponse>({ url: "/fortune/annual", method: "POST", data: data as unknown as Record<string, unknown> }),

  // 合婚配对
  compatibility: (data: CompatibilityRequest) =>
    request<CompatibilityResponse>({ url: "/compatibility", method: "POST", data: data as unknown as Record<string, unknown> }),

  // 择日选吉
  dateSelection: (data: DateSelectionRequest) =>
    request<DateSelectionResponse>({ url: "/date-selection", method: "POST", data: data as unknown as Record<string, unknown> }),

  // 姓名测算
  namingAnalyze: (data: NamingAnalyzeRequest) =>
    request<NamingAnalyzeResponse>({ url: "/naming/analyze", method: "POST", data: data as unknown as Record<string, unknown> }),

  // 起名建议
  namingSuggest: (data: NamingSuggestRequest) =>
    request<NamingSuggestResponse>({ url: "/naming/suggest", method: "POST", data: data as unknown as Record<string, unknown> }),

  // 年度详批报告
  detailedReport: (data: DetailedReportRequest) =>
    request<DetailedReportResponse>({ url: "/report/detailed", method: "POST", data: data as unknown as Record<string, unknown> }),

  // 姻缘时机预测
  marriageTiming: (data: MarriageTimingRequest) =>
    request<MarriageTimingResponse>({ url: "/marriage/timing", method: "POST", data: data as unknown as Record<string, unknown> }),

  // AI 对话
  chat: (data: ChatRequest) =>
    request<ChatResponse>({ url: "/chat", method: "POST", data: data as unknown as Record<string, unknown> }),

  // 生成分享卡片
  generateCard: (data: CardGenerateRequest) =>
    request<CardGenerateResponse>({ url: "/card/generate", method: "POST", data: data as unknown as Record<string, unknown> }),

  // === 用户 ===

  // 静默登录
  login: (data: LoginRequest) =>
    request<LoginResponse>({ url: "/user/login", method: "POST", data: data as unknown as Record<string, unknown> }),

  // 我的报告列表
  myReports: (openid: string) =>
    request<UserReportsResponse>({ url: `/user/reports?openid=${encodeURIComponent(openid)}`, method: "GET" }),
};
