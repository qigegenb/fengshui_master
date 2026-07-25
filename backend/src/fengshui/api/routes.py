"""FastAPI 路由定义。"""

import os
import tempfile
from datetime import datetime
from fastapi import APIRouter, File, UploadFile, HTTPException, Header, Depends

from .models import (
    BaZiRequest, BaZiResponse,
    FloorPlanRequest, FloorPlanResponse,
    ReportRequest, ReportResponse,
    AskRequest, AskResponse,
    FloorPlanCorrectRequest,
    HealthResponse,
)

router = APIRouter()

# 报告存储 (简易内存存储, 生产环境应入库)
_report_store: dict[str, dict] = {}


# === 认证 ===

def verify_api_key(x_api_key: str = Header(default="")):
    """API Key 认证 (三小程序各发一把 key)。"""
    # 开发模式: 空key或默认key均放行
    valid_keys = os.getenv("FS_API_KEYS", "dev-key-1,dev-key-2,dev-key-3").split(",")
    if not x_api_key or x_api_key in valid_keys:
        return True
    raise HTTPException(status_code=401, detail="Invalid API Key")


# === 健康检查 ===

@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="ok", version="0.1.0")


# === 八字 ===

@router.post("/bazi", response_model=BaZiResponse)
async def calc_bazi(req: BaZiRequest, auth: bool = Depends(verify_api_key)):
    """八字盘计算 (确定性, 可单独调)。"""
    from ..bazi import BaZiEngine

    engine = BaZiEngine()
    result = engine.calculate(
        req.birth_time, req.is_male,
        req.longitude, req.early_late_zi, req.use_true_solar_time,
    )

    return BaZiResponse(
        solar_time=result["solar_time"],
        true_solar_time=result["true_solar_time"],
        four_pillars=result["four_pillars"],
        day_master=result["day_master"],
        day_master_element=result["day_master_element"],
        day_master_name=result.get("day_master_name"),
        strength=result.get("strength"),
        favorable_elements=result.get("favorable_elements"),
        wuxing_count=result["wuxing_count"],
        ten_gods=result["ten_gods"],
        dayun=result["dayun"],
        rules_applied=result["rules_applied"],
    )


# === 户型图 ===

@router.post("/floor-plan", response_model=FloorPlanResponse)
async def upload_floor_plan(
    door_direction: str = "南",
    image: UploadFile = File(...),
    auth: bool = Depends(verify_api_key),
):
    """上传户型图 → 识别结果 (确定性)。"""
    from ..floor_plan import FloorPlanRecognizer

    # 保存上传的图片
    suffix = os.path.splitext(image.filename or "plan.png")[1] or ".png"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await image.read()
        tmp.write(content)
        tmp_path = tmp.name

    recognizer = FloorPlanRecognizer()
    result = recognizer.recognize(tmp_path, door_direction)

    # 清理临时文件
    try:
        os.unlink(tmp_path)
    except Exception:
        pass

    return FloorPlanResponse(
        outline_polygon=result["outline_polygon"],
        center=result["center"],
        main_door=result["main_door"],
        eight_palaces=result["eight_palaces"],
        missing_corners=result["missing_corners"],
        rooms=result["rooms"],
    )


@router.post("/floor-plan/correct", response_model=FloorPlanResponse)
async def correct_floor_plan(req: FloorPlanCorrectRequest, auth: bool = Depends(verify_api_key)):
    """提交用户校正后的户型 → 重算八宫。"""
    from ..floor_plan.missing_corner import divide_eight_palaces, detect_missing_corners
    from ..floor_plan.center import calc_center

    eight_palaces = divide_eight_palaces(req.outline_polygon, req.center, req.door_direction)
    missing_corners = detect_missing_corners(req.outline_polygon, req.center, eight_palaces)

    for mc in missing_corners:
        palace = mc.get("palace", "")
        if palace in eight_palaces:
            eight_palaces[palace]["missing_ratio"] = mc.get("missing_ratio", 0)
            eight_palaces[palace]["missing_severity"] = mc.get("severity", "")

    return FloorPlanResponse(
        outline_polygon=req.outline_polygon,
        center=req.center,
        main_door=req.main_door,
        eight_palaces=eight_palaces,
        missing_corners=missing_corners,
        rooms=req.rooms,
    )


# === 报告 (主接口) ===

@router.post("/report", response_model=ReportResponse)
async def generate_report(req: ReportRequest, auth: bool = Depends(verify_api_key)):
    """综合输入 → 确定性引擎 + 智能体 → 分段结构化报告。"""
    from ..bazi import BaZiEngine
    from ..rules import FengshuiEngine
    from ..agent import ReportAgent
    from .analysis import build_floor_analysis

    # 解析出生年份
    dt = datetime.strptime(req.birth_time, "%Y-%m-%d %H:%M")
    birth_year = dt.year

    # 八字引擎
    bazi_engine = BaZiEngine()
    bazi_result = bazi_engine.calculate(
        req.birth_time, req.is_male, req.longitude,
    )

    # 户型图识别 (如果有图片)
    floor_plan_data = None
    if req.image_path:
        from ..floor_plan import FloorPlanRecognizer
        recognizer = FloorPlanRecognizer()
        floor_plan_data = recognizer.recognize(req.image_path, req.door_direction, req.rooms_annotation)
    elif req.rooms_annotation:
        # 使用用户标注构建户型数据
        floor_plan_data = {
            "rooms": req.rooms_annotation,
            "main_door": {"direction": req.door_direction, "position": [0, 0]},
            "center": [0, 0],
            "outline_polygon": [[0, 0]],
            "eight_palaces": {},
            "missing_corners": [],
        }

    if floor_plan_data:
        floor_plan_data["external_sha"] = req.external_sha

    # 风水规则引擎
    feng_engine = FengshuiEngine()
    feng_result = feng_engine.calculate(
        birth_year, req.is_male, req.door_direction, floor_plan_data,
    )

    # 合并八字结果到结构化数据
    feng_result["structured_data"]["bazi"] = bazi_result

    # 确定性户型逐宫吉凶分析 (不依赖 LLM)
    floor_analysis = None
    if floor_plan_data:
        floor_analysis = build_floor_analysis(feng_result, floor_plan_data)

    # 智能体报告生成
    agent = ReportAgent()
    report = agent.generate_report(
        feng_result, feng_result["rules_traced"], req.user_brief,
    )

    # 存储报告
    _report_store[report["report_id"]] = report

    return ReportResponse(
        report_id=report["report_id"],
        summary=report["summary"],
        cards=report["cards"],
        rules_traced=report.get("rules_traced", feng_result["rules_traced"]),
        floor_analysis=floor_analysis,
    )


@router.post("/report/{report_id}/ask", response_model=AskResponse)
async def ask_report(report_id: str, req: AskRequest, auth: bool = Depends(verify_api_key)):
    """报告追问。"""
    if report_id not in _report_store:
        raise HTTPException(status_code=404, detail="Report not found")

    report_context = _report_store[report_id]

    from ..agent import ReportAgent
    agent = ReportAgent()
    result = agent.ask(report_context, req.question)

    return AskResponse(report_id=result["report_id"], answer=result["answer"])


@router.get("/report/{report_id}", response_model=ReportResponse)
async def get_report(report_id: str, auth: bool = Depends(verify_api_key)):
    """复看已生成报告。"""
    if report_id not in _report_store:
        raise HTTPException(status_code=404, detail="Report not found")
    report = _report_store[report_id]
    return ReportResponse(
        report_id=report["report_id"],
        summary=report["summary"],
        cards=report["cards"],
        rules_traced=report.get("rules_traced", []),
    )


# === 支付 (桩) ===

@router.post("/pay/order")
async def create_order(report_id: str = "", auth: bool = Depends(verify_api_key)):
    """支付下单 (桩, 各端回调地址区分)。"""
    return {"order_id": f"o_{int(datetime.now().timestamp())}", "report_id": report_id, "amount": 2990}


@router.post("/pay/callback")
async def pay_callback(data: dict, auth: bool = Depends(verify_api_key)):
    """支付回调 (幂等设计)。"""
    order_id = data.get("order_id", "")
    report_id = data.get("report_id", "")
    # 幂等: 已unlock则不重复
    if report_id in _report_store:
        report = _report_store[report_id]
        report["paid"] = True
    return {"status": "ok", "order_id": order_id}
