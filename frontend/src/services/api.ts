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
} from "./types";

const BASE_URL = "http://localhost:8000/api/v1";
const API_KEY = "dev-key-1";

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
        name: "file",
        formData: { door_direction: doorDirection },
        header: { "X-API-Key": API_KEY },
        success: (res) => {
          if (res.statusCode >= 200 && res.statusCode < 300) {
            resolve(JSON.parse(res.data) as FloorPlanResponse);
          } else {
            reject(new Error(res.data));
          }
        },
        fail: reject,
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
};
