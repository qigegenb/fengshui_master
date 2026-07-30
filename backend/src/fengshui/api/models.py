"""FastAPI 路由 + Pydantic 模型。

服务三小程序的统一 API。
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# === 请求模型 ===

class BaZiRequest(BaseModel):
    birth_time: str = Field(..., description="出生时间 YYYY-MM-DD HH:MM")
    is_male: bool = Field(True, description="是否男命")
    longitude: float = Field(116.4, description="经度")
    early_late_zi: bool = Field(True, description="区分早晚子时")
    use_true_solar_time: bool = Field(True, description="使用真太阳时")


class FloorPlanRequest(BaseModel):
    door_direction: str = Field("南", description="大门朝向")
    rooms_annotation: Optional[list[dict]] = Field(None, description="用户标注房间")


class ReportRequest(BaseModel):
    birth_time: str = Field(..., description="出生时间 YYYY-MM-DD HH:MM")
    is_male: bool = Field(True)
    longitude: float = Field(116.4)
    door_direction: str = Field("南")
    image_path: Optional[str] = Field(None, description="户型图路径(已上传)")
    rooms_annotation: Optional[list[dict]] = None
    external_sha: list[str] = Field(default_factory=list, description="外煞勾选")
    user_brief: str = Field("", description="用户简述")
    openid: str = Field("", description="用户openid(关联报告归属)")


class AskRequest(BaseModel):
    question: str


class FloorPlanCorrectRequest(BaseModel):
    outline_polygon: list[list[int]]
    center: list[float]
    main_door: dict
    rooms: list[dict]
    door_direction: str = "南"


# === 新增请求模型 ===

class FortuneDailyRequest(BaseModel):
    """每日运势请求"""
    birth_time: str = Field(..., description="出生时间 YYYY-MM-DD HH:MM")
    is_male: bool = Field(True, description="是否男命")
    longitude: float = Field(116.4, description="经度")
    target_date: Optional[str] = Field(None, description="目标日期 YYYY-MM-DD，默认今天")


class FortuneAnnualRequest(BaseModel):
    """流年运势请求"""
    birth_time: str = Field(..., description="出生时间 YYYY-MM-DD HH:MM")
    is_male: bool = Field(True, description="是否男命")
    longitude: float = Field(116.4, description="经度")
    target_year: Optional[int] = Field(None, description="目标年份，默认当年")


class CompatibilityRequest(BaseModel):
    """合婚配对请求"""
    male_birth_time: str = Field(..., description="男方出生时间 YYYY-MM-DD HH:MM")
    female_birth_time: str = Field(..., description="女方出生时间 YYYY-MM-DD HH:MM")
    male_longitude: float = Field(116.4, description="男方经度")
    female_longitude: float = Field(116.4, description="女方经度")


class DateSelectionRequest(BaseModel):
    """择日选吉请求"""
    birth_time: str = Field(..., description="出生时间 YYYY-MM-DD HH:MM")
    is_male: bool = Field(True, description="是否男命")
    longitude: float = Field(116.4, description="经度")
    event_type: str = Field(..., description="事项类型：搬家/开业/婚嫁/动土/出行/祈福/纳财/安床")
    start_date: Optional[str] = Field(None, description="起始日期 YYYY-MM-DD，默认今天")
    days: int = Field(30, description="查询天数，默认30天")


class NamingAnalyzeRequest(BaseModel):
    """姓名测算请求"""
    surname: str = Field(..., description="姓氏")
    given_name: str = Field(..., description="名字")
    birth_time: Optional[str] = Field(None, description="出生时间 YYYY-MM-DD HH:MM（可选，用于八字匹配）")
    is_male: bool = Field(True, description="是否男命")


class NamingSuggestRequest(BaseModel):
    """起名建议请求"""
    surname: str = Field(..., description="姓氏")
    birth_time: str = Field(..., description="出生时间 YYYY-MM-DD HH:MM")
    is_male: bool = Field(True, description="是否男命")
    count: int = Field(5, description="推荐数量")


class DetailedReportRequest(BaseModel):
    """年度详批报告请求"""
    birth_time: str = Field(..., description="出生时间 YYYY-MM-DD HH:MM")
    is_male: bool = Field(True, description="是否男命")
    longitude: float = Field(116.4, description="经度")
    target_year: Optional[int] = Field(None, description="目标年份，默认当年")
    openid: str = Field("", description="用户openid(关联报告归属)")


class MarriageTimingRequest(BaseModel):
    """姻缘时机预测请求"""
    birth_time: str = Field(..., description="出生时间 YYYY-MM-DD HH:MM")
    is_male: bool = Field(True, description="是否男命")
    longitude: float = Field(116.4, description="经度")


class ChatRequest(BaseModel):
    """AI对话请求"""
    session_id: Optional[str] = Field(None, description="会话ID，首次对话可不传")
    message: str = Field(..., description="用户消息")
    context_type: Optional[str] = Field(None, description="上下文类型：bazi/floor_plan/report")
    context_data: Optional[dict] = Field(None, description="上下文数据")


class CardGenerateRequest(BaseModel):
    """分享卡片生成请求"""
    card_type: str = Field(..., description="卡片类型：mingge/hehun/yunshi")
    data: dict = Field(..., description="卡片数据")
    style: str = Field("shuimo", description="风格：shuimo/guochao/jianyue")
    nickname: Optional[str] = Field(None, description="用户昵称")


class LoginRequest(BaseModel):
    """静默登录请求"""
    platform: str = Field("weapp", description="平台：weapp/tt")
    code: str = Field("", description="Taro.login() 获取的 code")
    openid: Optional[str] = Field(None, description="开发模式可直接传 openid")


class PayOrderRequest(BaseModel):
    """支付下单请求"""
    openid: str = Field("", description="用户openid")
    report_id: str = Field("", description="关联报告ID")


# === 响应模型 ===

class BaZiResponse(BaseModel):
    solar_time: str
    true_solar_time: str
    four_pillars: dict
    day_master: str
    day_master_element: str
    day_master_name: Optional[str] = None
    strength: Optional[str] = None
    favorable_elements: Optional[list[str]] = None
    wuxing_count: dict
    ten_gods: dict
    dayun: list
    rules_applied: list[str]


class FloorPlanResponse(BaseModel):
    outline_polygon: list
    center: list
    main_door: dict
    eight_palaces: dict
    missing_corners: list
    rooms: list


class ReportResponse(BaseModel):
    report_id: str
    summary: dict
    cards: list
    rules_traced: list[str]
    floor_analysis: Optional[dict] = Field(None, description="确定性户型逐宫吉凶分析")


class AskResponse(BaseModel):
    report_id: str
    answer: str


class HealthResponse(BaseModel):
    status: str
    version: str


# === 新增响应模型 ===

class FortuneDailyResponse(BaseModel):
    """每日运势响应"""
    date: str
    day_ganzhi: str
    score: int
    dimensions: dict  # {career, wealth, love, health}
    yi: list[str]
    ji: list[str]
    lucky_color: str
    lucky_number: int
    nobleman_direction: str
    summary: str


class FortuneAnnualResponse(BaseModel):
    """流年运势响应"""
    year: int
    liunian_ganzhi: str
    year_score: int
    base_tone: str
    keywords: list[str]
    monthly_scores: list[dict]
    taisui: dict
    dayun_info: dict
    warnings: list[dict]
    remedies: list[str]
    decade_trend: list[dict]


class CompatibilityResponse(BaseModel):
    """合婚配对响应"""
    total_score: int
    dimensions: list[dict]
    summary: str
    advice: list[str]
    male_info: dict
    female_info: dict


class DateSelectionResponse(BaseModel):
    """择日选吉响应"""
    event_type: str
    user_shengxiao: str
    date_range: dict
    recommended_dates: list[dict]
    total_auspicious: int
    event_advice: str


class NamingAnalyzeResponse(BaseModel):
    """姓名测算响应"""
    name: str
    surname: str
    given_name: str
    wuge: dict
    sancai: dict
    sancai_advice: list[str]
    name_wuxing: dict
    bazi_match: Optional[dict] = None
    total_score: int
    evaluation: dict


class NamingSuggestResponse(BaseModel):
    """起名建议响应"""
    surname: str
    suggestions: list[dict]
    favorable_elements: list[str]


class DetailedReportResponse(BaseModel):
    """年度详批报告响应"""
    report_id: str
    bazi_info: dict
    geju: dict
    yongshen: dict
    dayun_analysis: list[dict]
    liunian_analysis: dict
    summary: str
    cards: list[dict]


class MarriageTimingResponse(BaseModel):
    """姻缘时机预测响应"""
    spouse_star: str = Field(..., description="配偶星(男命财星/女命官星)")
    spouse_palace: str = Field(..., description="配偶宫(日支)")
    natal_analysis: dict = Field(..., description="命局姻缘分析")
    yearly_predictions: list[dict] = Field(..., description="未来逐年姻缘预测")
    best_years: list[int] = Field(..., description="最佳姻缘年")
    natal_reading: str = Field(..., description="大白话命局姻缘解读(LLM/兜底)")
    summary: str = Field(..., description="大白话总结")
    advice: list[str] = Field(..., description="大白话建议")
    year_comments: dict = Field(..., description="{年份: 大白话点评}")


class ChatResponse(BaseModel):
    """AI对话响应"""
    session_id: str
    reply: str
    remaining_quota: int


class CardGenerateResponse(BaseModel):
    """分享卡片响应"""
    card_type: str
    title: str
    data: dict
    style_config: dict
    qr_code_url: str


class LoginResponse(BaseModel):
    """静默登录响应"""
    openid: str
    nickname: str
    created_at: str


class UserReportsResponse(BaseModel):
    """用户报告列表响应"""
    openid: str
    reports: list[dict]
