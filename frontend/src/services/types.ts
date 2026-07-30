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
  openid?: string;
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

// === 新增请求类型 ===

export interface FortuneDailyRequest {
  birth_time: string;
  is_male: boolean;
  longitude?: number;
  target_date?: string;
}

export interface FortuneAnnualRequest {
  birth_time: string;
  is_male: boolean;
  longitude?: number;
  target_year?: number;
}

export interface CompatibilityRequest {
  male_birth_time: string;
  female_birth_time: string;
  male_longitude?: number;
  female_longitude?: number;
}

export interface DateSelectionRequest {
  birth_time: string;
  is_male: boolean;
  longitude?: number;
  event_type: string;
  start_date?: string;
  days?: number;
}

export interface NamingAnalyzeRequest {
  surname: string;
  given_name: string;
  birth_time?: string;
  is_male?: boolean;
}

export interface NamingSuggestRequest {
  surname: string;
  birth_time: string;
  is_male?: boolean;
  count?: number;
}

export interface DetailedReportRequest {
  birth_time: string;
  is_male: boolean;
  longitude?: number;
  target_year?: number;
  openid?: string;
}

export interface MarriageTimingRequest {
  birth_time: string;
  is_male: boolean;
  longitude?: number;
}

export interface ChatRequest {
  session_id?: string;
  message: string;
  context_type?: string;
  context_data?: Record<string, unknown>;
}

export interface CardGenerateRequest {
  card_type: string;
  data: Record<string, unknown>;
  style?: string;
  nickname?: string;
}

// === 新增响应类型 ===

export interface FortuneDailyResponse {
  date: string;
  day_ganzhi: string;
  score: number;
  dimensions: {
    career: number;
    wealth: number;
    love: number;
    health: number;
  };
  yi: string[];
  ji: string[];
  lucky_color: string;
  lucky_number: number;
  nobleman_direction: string;
  summary: string;
}

export interface MonthlyScore {
  month: number;
  month_name: string;
  ganzhi: string;
  score: number;
  keyword: string;
}

export interface FortuneAnnualResponse {
  year: number;
  liunian_ganzhi: string;
  year_score: number;
  base_tone: string;
  keywords: string[];
  monthly_scores: MonthlyScore[];
  taisui: {
    is_fan: boolean;
    types: string[];
    descriptions: string[];
  };
  dayun_info: Record<string, unknown>;
  warnings: Array<{ type: string; level: string; description: string }>;
  remedies: string[];
  decade_trend: Array<{ year: number; ganzhi: string; score: number }>;
}

export interface CompatibilityDimension {
  name: string;
  weight: number;
  score: number;
  detail: string;
}

export interface CompatibilityResponse {
  total_score: number;
  dimensions: CompatibilityDimension[];
  summary: string;
  advice: string[];
  male_info: {
    day_master: string;
    day_master_element: string;
    shengxiao: string;
    nayin: string;
  };
  female_info: {
    day_master: string;
    day_master_element: string;
    shengxiao: string;
    nayin: string;
  };
}

export interface AuspiciousDate {
  date: string;
  weekday: string;
  ganzhi: string;
  jianxing: string;
  score: number;
  is_auspicious: boolean;
  yi: string[];
  ji: string[];
  reasons: string[];
  lucky_hours: Array<{ zhi: string; name: string; time_range: string }>;
}

export interface DateSelectionResponse {
  event_type: string;
  user_shengxiao: string;
  date_range: { start: string; end: string };
  recommended_dates: AuspiciousDate[];
  total_auspicious: number;
  event_advice: string;
}

export interface WugeInfo {
  number: number;
  jixiong: string;
  description: string;
  wuxing: string;
}

export interface NamingAnalyzeResponse {
  name: string;
  surname: string;
  given_name: string;
  wuge: {
    tiange: WugeInfo;
    renge: WugeInfo;
    dige: WugeInfo;
    waige: WugeInfo;
    zonge: WugeInfo;
  };
  sancai: {
    configuration: string;
    jixiong: string;
    description: string;
    score: number;
  };
  sancai_advice: string[];
  name_wuxing: Record<string, unknown>;
  bazi_match?: Record<string, unknown>;
  total_score: number;
  evaluation: {
    level: string;
    summary: string;
    strengths: string[];
    weaknesses: string[];
  };
}

export interface NamingSuggestResponse {
  surname: string;
  suggestions: Array<{
    name: string;
    char: string;
    wuxing: string;
    score: number;
    wuge_summary: string;
  }>;
  favorable_elements: string[];
}

export interface DetailedReportResponse {
  report_id: string;
  bazi_info: Record<string, unknown>;
  geju: Record<string, unknown>;
  yongshen: Record<string, unknown>;
  dayun_analysis: Array<Record<string, unknown>>;
  liunian_analysis: Record<string, unknown>;
  summary: string;
  cards: Array<Record<string, unknown>>;
}

export interface MarriageTimingYearPrediction {
  year: number;
  ganzhi: string;
  age: number;
  score: number;
  signals: string[];
  level: "强" | "中" | "弱" | string;
}

export interface MarriageTimingResponse {
  spouse_star: string;
  spouse_palace: string;
  natal_analysis: {
    star_present: boolean;
    star_count: number;
    palace_state: string;
    description?: string;
  };
  yearly_predictions: MarriageTimingYearPrediction[];
  best_years: number[];
  natal_reading: string;
  summary: string;
  advice: string[];
  year_comments: Record<string, string>;
}

export interface ChatResponse {
  session_id: string;
  reply: string;
  remaining_quota: number;
}

export interface CardGenerateResponse {
  card_type: string;
  title: string;
  data: Record<string, unknown>;
  style_config: Record<string, unknown>;
  qr_code_url: string;
}

// === 用户/登录 ===

export interface LoginRequest {
  platform: "weapp" | "tt";
  code: string;
  openid?: string;
}

export interface LoginResponse {
  openid: string;
  nickname: string;
  created_at: string;
}

export interface UserReportsResponse {
  openid: string;
  reports: Array<{
    report_id: string;
    headline: string;
    score: number;
    created_at: string;
  }>;
}
