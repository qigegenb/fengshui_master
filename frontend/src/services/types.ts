/**
 * 从后端 OpenAPI schema 生成的 TypeScript 类型定义
 * 对应后端 API: /api/v1/*
 */

// === 请求类型 ===

export interface BaZiRequest {
  birth_time: string;
  is_male: boolean;
  longitude?: number;
  early_late_zi?: "early" | "late";
  use_true_solar_time?: boolean;
}

export interface FloorPlanCorrectRequest {
  outline_polygon: number[][];
  center: number[];
  door_direction: string;
  main_door: { position: number[]; direction: string };
  rooms: Array<{ name: string; polygon: number[][]; palace?: string }>;
}

export interface ReportRequest {
  birth_time: string;
  is_male: boolean;
  longitude?: number;
  door_direction?: string;
  image_path?: string;
  rooms_annotation?: Array<{ name: string; polygon: number[][] }>;
  external_sha?: string[];
  user_brief?: string;
}

export interface AskRequest {
  question: string;
}

// === 响应类型 ===

export interface HealthResponse {
  status: string;
  version: string;
}

export interface BaZiResponse {
  solar_time: string;
  true_solar_time: string;
  four_pillars: { year: string; month: string; day: string; hour: string };
  day_master: string;
  day_master_element: string;
  day_master_name?: string;
  strength?: string;
  favorable_elements?: string[];
  wuxing_count: Record<string, number>;
  ten_gods: Record<string, unknown>;
  dayun: Array<{ age: number; ganzhi: string; age_range: string }>;
  rules_applied: string[];
}

export interface FloorPlanResponse {
  outline_polygon: number[][];
  center: number[];
  main_door: { position: number[]; direction: string };
  eight_palaces: Record<string, unknown>;
  missing_corners: Array<{ palace: string; severity: string }>;
  rooms: Array<{ name: string; polygon: number[][]; palace: string }>;
}

export interface FloorAnalysisPalaceIssue {
  type: string;
  star: string;
  severity: string;
  impact: string;
  remedies: string[];
  rooms: string[];
}

export interface FloorAnalysisPalace {
  direction: string;
  star: string;
  auspicious: boolean;
  rooms: string[];
  issues: FloorAnalysisPalaceIssue[];
}

export interface FloorAnalysisHighlight {
  direction: string;
  star: string;
  rooms: string[];
  impact: string;
  brief: string;
}

export interface FloorAnalysisExternalIssue {
  type: string;
  severity: string;
  impact: string;
  remedies: string[];
  brief: string;
}

export interface FloorAnalysis {
  palaces: FloorAnalysisPalace[];
  highlights: FloorAnalysisHighlight[];
  external_issues: FloorAnalysisExternalIssue[];
  score: number;
  house_gua: string;
  life_gua: string;
  compatibility: string;
}

export interface ReportResponse {
  report_id: string;
  summary: { headline: string; score: number; overview?: string };
  cards: Array<ReportCard>;
  rules_traced: string[];
  floor_analysis?: FloorAnalysis | null;
}

export interface ReportCard {
  type: "bazi" | "house_match" | "issues" | "flying_stars" | "text";
  title: string;
  data: unknown;
}

export interface AskResponse {
  report_id: string;
  answer: string;
}
