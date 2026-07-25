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


class AskRequest(BaseModel):
    question: str


class FloorPlanCorrectRequest(BaseModel):
    outline_polygon: list[list[int]]
    center: list[float]
    main_door: dict
    rooms: list[dict]
    door_direction: str = "南"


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
