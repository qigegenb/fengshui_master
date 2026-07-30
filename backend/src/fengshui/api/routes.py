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
    # 新增模型
    FortuneDailyRequest, FortuneDailyResponse,
    FortuneAnnualRequest, FortuneAnnualResponse,
    CompatibilityRequest, CompatibilityResponse,
    DateSelectionRequest, DateSelectionResponse,
    NamingAnalyzeRequest, NamingAnalyzeResponse,
    NamingSuggestRequest, NamingSuggestResponse,
    DetailedReportRequest, DetailedReportResponse,
    MarriageTimingRequest, MarriageTimingResponse,
    ChatRequest, ChatResponse,
    CardGenerateRequest, CardGenerateResponse,
    LoginRequest, LoginResponse,
    PayOrderRequest, UserReportsResponse,
)
from . import db

router = APIRouter()


# === 认证 ===

def verify_api_key(x_api_key: str = Header(default="")):
    """API Key 认证 (三小程序各发一把 key)。

    生产模式 (FS_ENV=production): 空 key 一律拒绝。
    开发模式: 空 key 放行，方便本地调试。
    """
    valid_keys = [k.strip() for k in os.getenv("FS_API_KEYS", "dev-key-1,dev-key-2,dev-key-3").split(",") if k.strip()]
    if x_api_key and x_api_key.strip() in valid_keys:
        return True
    if os.getenv("FS_ENV", "development") != "production" and not x_api_key:
        return True
    raise HTTPException(status_code=401, detail="Invalid API Key")


# === 用户 ===

@router.post("/user/login", response_model=LoginResponse)
async def user_login(req: LoginRequest):
    """静默登录。

    开发模式: 直接传 openid 或用 code 生成确定性 openid。
    生产环境: 用 code 调微信 code2Session / 抖音 code2Session 换真实 openid。
    """
    openid = req.openid or ""
    if not openid:
        # TODO 生产: 微信 https://api.weixin.qq.com/sns/jscode2session
        #          抖音 https://developer.toutiao.com/api/apps/v2/jscode2session
        openid = db.dev_openid(req.platform, req.code or "anonymous")

    user = db.upsert_user(openid, req.platform)
    return LoginResponse(
        openid=user["openid"],
        nickname=user["nickname"],
        created_at=user["created_at"],
    )


@router.get("/user/reports", response_model=UserReportsResponse)
async def user_reports(openid: str = "", auth: bool = Depends(verify_api_key)):
    """查询用户的报告列表（最新在前）。"""
    reports = db.list_reports(openid) if openid else []
    return UserReportsResponse(openid=openid, reports=reports)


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

    tmp_path = None
    try:
        # 保存上传的图片
        suffix = os.path.splitext(image.filename or "plan.png")[1] or ".png"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            content = await image.read()
            tmp.write(content)
            tmp_path = tmp.name

        recognizer = FloorPlanRecognizer()
        result = recognizer.recognize(tmp_path, door_direction)
    finally:
        # 清理临时文件（识别抛错也必须执行）
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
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

    # 持久化报告 (入库, 重启不丢)
    db.save_report(report["report_id"], req.openid, report)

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
    report_context = db.load_report(report_id)
    if report_context is None:
        raise HTTPException(status_code=404, detail="Report not found")

    from ..agent import ReportAgent
    agent = ReportAgent()
    result = agent.ask(report_context, req.question)

    return AskResponse(report_id=result["report_id"], answer=result["answer"])


@router.get("/report/{report_id}", response_model=ReportResponse)
async def get_report(report_id: str, auth: bool = Depends(verify_api_key)):
    """复看已生成报告。"""
    report = db.load_report(report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return ReportResponse(
        report_id=report["report_id"],
        summary=report["summary"],
        cards=report["cards"],
        rules_traced=report.get("rules_traced", []),
    )


# === 支付 (桩, 订单入库) ===

PRICE_CENTS = 990  # ¥9.9

@router.post("/pay/order")
async def create_order(req: PayOrderRequest, auth: bool = Depends(verify_api_key)):
    """支付下单 (桩, 各端回调地址区分)。订单入库, 待对接真实支付。"""
    order_id = f"o_{int(datetime.now().timestamp())}"
    order = db.create_order(order_id, req.openid, req.report_id, PRICE_CENTS)
    return {"order_id": order_id, "report_id": req.report_id, "amount": PRICE_CENTS, "status": order["status"]}


@router.post("/pay/callback")
async def pay_callback(data: dict, auth: bool = Depends(verify_api_key)):
    """支付回调 (幂等设计)。"""
    order_id = data.get("order_id", "")
    # 幂等: 标记订单已支付
    db.mark_order_paid(order_id)
    # 同步解锁报告
    order = db.get_order(order_id)
    if order:
        report = db.load_report(order["report_id"])
        if report:
            report["paid"] = True
            db.save_report(order["report_id"], order["openid"], report)
    return {"status": "ok", "order_id": order_id}


# === 每日运势 ===

@router.post("/fortune/daily", response_model=FortuneDailyResponse)
async def fortune_daily(req: FortuneDailyRequest, auth: bool = Depends(verify_api_key)):
    """每日运势计算。"""
    from datetime import date as date_type
    from ..bazi import BaZiEngine
    from ..bazi.fortune import daily_fortune

    engine = BaZiEngine()
    bazi_result = engine.calculate(req.birth_time, req.is_male, req.longitude)

    target_date = None
    if req.target_date:
        target_date = date_type.fromisoformat(req.target_date)

    result = daily_fortune(bazi_result, target_date)
    return FortuneDailyResponse(**result)


# === 流年运势 ===

@router.post("/fortune/annual", response_model=FortuneAnnualResponse)
async def fortune_annual(req: FortuneAnnualRequest, auth: bool = Depends(verify_api_key)):
    """流年运势报告。"""
    from ..bazi import BaZiEngine
    from ..bazi.annual_fortune import annual_fortune

    engine = BaZiEngine()
    bazi_result = engine.calculate(req.birth_time, req.is_male, req.longitude)

    result = annual_fortune(bazi_result, req.target_year)
    return FortuneAnnualResponse(**result)


# === 合婚配对 ===

@router.post("/compatibility", response_model=CompatibilityResponse)
async def compatibility_calc(req: CompatibilityRequest, auth: bool = Depends(verify_api_key)):
    """合婚配对分析。"""
    from ..bazi import BaZiEngine
    from ..bazi.compatibility import compatibility

    engine = BaZiEngine()
    male_bazi = engine.calculate(req.male_birth_time, True, req.male_longitude)
    female_bazi = engine.calculate(req.female_birth_time, False, req.female_longitude)

    result = compatibility(male_bazi, female_bazi)
    return CompatibilityResponse(**result)


# === 姻缘时机预测 ===

@router.post("/marriage/timing", response_model=MarriageTimingResponse)
async def marriage_timing_api(req: MarriageTimingRequest, auth: bool = Depends(verify_api_key)):
    """姻缘时机预测：确定性引擎推演 + LLM 大白话润色(降级用规则文案)。"""
    from ..bazi import BaZiEngine, marriage_timing
    from ..agent import ReportAgent

    engine = BaZiEngine()
    bazi_result = engine.calculate(req.birth_time, req.is_male, req.longitude)

    result = marriage_timing(bazi_result, req.is_male)        # 确定性引擎
    result.update(ReportAgent().polish_marriage(result))       # LLM 润色/降级

    return MarriageTimingResponse(**result)


# === 择日选吉 ===

@router.post("/date-selection", response_model=DateSelectionResponse)
async def date_selection_calc(req: DateSelectionRequest, auth: bool = Depends(verify_api_key)):
    """择日选吉。"""
    from datetime import date as date_type
    from ..bazi import BaZiEngine
    from ..bazi.date_selection import date_selection

    engine = BaZiEngine()
    bazi_result = engine.calculate(req.birth_time, req.is_male, req.longitude)

    start_date = None
    if req.start_date:
        start_date = date_type.fromisoformat(req.start_date)

    result = date_selection(bazi_result, req.event_type, start_date, req.days)
    return DateSelectionResponse(**result)


# === 姓名测算 ===

@router.post("/naming/analyze", response_model=NamingAnalyzeResponse)
async def naming_analyze(req: NamingAnalyzeRequest, auth: bool = Depends(verify_api_key)):
    """姓名测算分析。"""
    from ..naming import NamingAnalyzer
    from ..bazi import BaZiEngine

    analyzer = NamingAnalyzer()

    bazi_result = None
    if req.birth_time:
        engine = BaZiEngine()
        bazi_result = engine.calculate(req.birth_time, req.is_male)

    result = analyzer.analyze(req.surname, req.given_name, bazi_result)
    return NamingAnalyzeResponse(**result)


@router.post("/naming/suggest", response_model=NamingSuggestResponse)
async def naming_suggest(req: NamingSuggestRequest, auth: bool = Depends(verify_api_key)):
    """起名建议。"""
    from ..naming import NamingAnalyzer
    from ..bazi import BaZiEngine

    engine = BaZiEngine()
    bazi_result = engine.calculate(req.birth_time, req.is_male)

    analyzer = NamingAnalyzer()
    suggestions = analyzer.suggest_names(req.surname, bazi_result, req.count)

    return NamingSuggestResponse(
        surname=req.surname,
        suggestions=suggestions,
        favorable_elements=bazi_result.get("favorable_elements", []),
    )


# === 年度详批报告 ===

# 大运五行关系点评模板
_DAYUN_COMMENTS = {
    "生": "印星大运，贵人相助，学业事业有成，宜进修学习",
    "同": "比劫大运，合作共赢，朋友助力，但防破财耗损",
    "被生": "食伤大运，才华施展，创意丰收，利表达创作",
    "被克": "财星大运，求财有道，收入增长，注意身体健康",
    "克": "官杀大运，压力与机遇并存，事业有突破可能",
}

# 月度运势建议模板
_MONTHLY_ADVICE = {
    75: "运势旺盛，宜主动出击，把握机会",
    60: "运势平稳，宜稳步推进，不宜冒进",
    45: "运势一般，宜守成为主，谨慎决策",
    0: "运势低迷，宜静待时机，避免重大决策",
}

# 用神对应幸运元素
_LUCKY_MAP = {
    "金": {"color": "白色、银色", "direction": "西方", "number": "4、9"},
    "木": {"color": "绿色、青色", "direction": "东方", "number": "3、8"},
    "水": {"color": "黑色、蓝色", "direction": "北方", "number": "1、6"},
    "火": {"color": "红色、紫色", "direction": "南方", "number": "2、7"},
    "土": {"color": "黄色、棕色", "direction": "中央", "number": "5、0"},
}


@router.post("/report/detailed", response_model=DetailedReportResponse)
async def detailed_report(req: DetailedReportRequest, auth: bool = Depends(verify_api_key)):
    """年度详批报告 - 付费级深度分析。"""
    import uuid
    from ..bazi import BaZiEngine
    from ..bazi.geju import determine_geju
    from ..bazi.annual_fortune import annual_fortune
    from ..bazi.ganzhi import GAN_WUXING
    from ..bazi.wuxing import relation
    from ..agent.llm import call_llm_text

    engine = BaZiEngine()
    bazi_result = engine.calculate(req.birth_time, req.is_male, req.longitude)

    # 格局判定
    geju = determine_geju(bazi_result)
    ge_desc = geju.get("description", {})

    # 格局详解（五维分析）
    ge_detail = {
        "ge_name": geju.get("ge_name", "普通格局"),
        "ge_level": geju.get("ge_level", {}).get("level", "中等格局"),
        "nature": ge_desc.get("nature", ""),
        "career": ge_desc.get("career", ""),
        "wealth": ge_desc.get("wealth", ""),
        "marriage": ge_desc.get("marriage", ""),
        "health": ge_desc.get("health", ""),
    }

    # 用神分析
    yongshen = geju.get("yongshen", {})
    yongshen_element = yongshen.get("yongshen", "")
    lucky = _LUCKY_MAP.get(yongshen_element, _LUCKY_MAP["土"])

    # 大运点评
    day_master_element = bazi_result.get("day_master_element", "")
    dayun_analysis = []
    for dy in bazi_result.get("dayun", []):
        dy_gz = dy.get("ganzhi", "")
        dy_gan = dy_gz[0] if dy_gz else ""
        dy_element = GAN_WUXING.get(dy_gan, "")
        rel = relation(dy_element, day_master_element) if dy_element and day_master_element else ""
        dayun_analysis.append({
            "ganzhi": dy_gz,
            "age_range": dy.get("age_range", ""),
            "element": dy_element,
            "relation": rel,
            "comment": _DAYUN_COMMENTS.get(rel, "平稳过渡，顺势而为"),
        })

    # 流年分析
    liunian = annual_fortune(bazi_result, req.target_year)

    # 月度详细分析（含建议）
    monthly_detail = []
    for m in liunian["monthly_scores"]:
        score = m["score"]
        threshold = max((t for t in _MONTHLY_ADVICE if t <= score), default=0)
        advice = _MONTHLY_ADVICE[threshold]
        monthly_detail.append({**m, "advice": advice})

    # 犯太岁化解建议
    taisui_remedies = []
    if liunian["taisui"]["is_fan"]:
        taisui_remedies = [
            "年初拜太岁，年末谢太岁",
            "佩戴本命佛或相合生肖饰品",
            "多行善事，积累福报",
        ]
        if "冲太岁" in liunian["taisui"]["types"]:
            taisui_remedies.append("冲太岁年份宜主动求变，以动化冲")
        if "值太岁" in liunian["taisui"]["types"]:
            taisui_remedies.append("本命年宜穿红色内衣，化解太岁")

    # 幸运元素
    lucky_elements = {
        "color": lucky["color"],
        "direction": lucky["direction"],
        "number": lucky["number"],
    }

    # LLM 生成深度总结（付费功能用 pro 模型）
    llm_summary = ""
    try:
        summary_prompt = (
            f"根据以下八字分析结果，生成一段 200 字左右的年度运势总结。\n"
            f"要求：通俗易懂，避免术语堆砌；给出具体建议（事业/财运/感情/健康）；语气积极但不过度承诺。\n\n"
            f"命局：{ge_detail['ge_name']}，{ge_detail['ge_level']}，用神{yongshen_element}\n"
            f"性格：{ge_detail.get('nature', '')}\n"
            f"流年：{liunian['year']}年{liunian['liunian_ganzhi']}年，评分{liunian['year_score']}分\n"
            f"基调：{liunian['base_tone']}\n"
            f"关键词：{','.join(liunian['keywords'])}\n"
            f"{'犯' + ','.join(liunian['taisui']['types']) if liunian['taisui']['is_fan'] else '本年不犯太岁'}"
        )
        llm_summary = call_llm_text(
            [{"role": "user", "content": summary_prompt}],
            tier="pro",
        ) or ""
    except Exception:
        llm_summary = ""

    # 综合总结（LLM 失败时的 fallback）
    summary = llm_summary or (
        f"{ge_detail['ge_name']}，{ge_detail['ge_level']}。"
        f"{ge_detail.get('nature', '')}"
        f"{liunian['year']}年{liunian['liunian_ganzhi']}年，{liunian['base_tone']}，"
        f"年度评分{liunian['year_score']}分。"
    )

    report_id = f"dr_{uuid.uuid4().hex[:12]}"

    resp = DetailedReportResponse(
        report_id=report_id,
        bazi_info={
            "four_pillars": bazi_result["four_pillars"],
            "day_master": bazi_result["day_master"],
            "day_master_element": bazi_result["day_master_element"],
            "strength": bazi_result.get("strength"),
            "wuxing_count": bazi_result["wuxing_count"],
        },
        geju=ge_detail,
        yongshen=yongshen,
        dayun_analysis=dayun_analysis,
        liunian_analysis={
            "year": liunian["year"],
            "liunian_ganzhi": liunian["liunian_ganzhi"],
            "year_score": liunian["year_score"],
            "base_tone": liunian["base_tone"],
            "keywords": liunian["keywords"],
            "monthly_detail": monthly_detail,
            "taisui": liunian["taisui"],
            "taisui_remedies": taisui_remedies,
            "lucky_elements": lucky_elements,
            "decade_trend": liunian["decade_trend"],
        },
        summary=summary,
        cards=[],
    )

    # 持久化详批报告
    db.save_report(report_id, req.openid, resp.model_dump())

    return resp


# === AI 对话 ===

# 每日免费对话配额
CHAT_DAILY_QUOTA = 3

@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, auth: bool = Depends(verify_api_key)):
    """AI 风水师对话。会话与配额持久化到 SQLite，重启不丢失。"""
    import uuid
    from datetime import date as date_type

    today = date_type.today().isoformat()

    # 获取或创建会话（落库）
    session_id = req.session_id or f"chat_{uuid.uuid4().hex[:12]}"
    session = db.load_chat_session(session_id)
    if session is None:
        session = {
            "messages": [],
            "context": req.context_data,
            "quota": CHAT_DAILY_QUOTA,
            "quota_date": today,
        }
    elif session.get("quota_date") != today:
        # 跨天重置免费配额
        session["quota"] = CHAT_DAILY_QUOTA
        session["quota_date"] = today

    # 检查配额
    if session["quota"] <= 0:
        db.save_chat_session(session_id, session["messages"], session["context"], session["quota"], session["quota_date"])
        return ChatResponse(
            session_id=session_id,
            reply="今日免费对话次数已用完，升级会员可无限对话。",
            remaining_quota=0,
        )

    # 记录用户消息
    session["messages"].append({"role": "user", "content": req.message})

    # 调用 LLM 生成回复 (简化版，实际应调用 agent)
    try:
        from ..agent import ReportAgent
        agent = ReportAgent()
        # 构建上下文
        context = session.get("context", {})
        reply = agent.ask({"summary": context, "cards": []}, req.message)
        reply_text = reply.get("answer", "抱歉，我暂时无法回答这个问题。")
    except Exception as e:
        reply_text = f"抱歉，出现了一些问题：{str(e)}"

    # 记录回复并扣减配额，持久化
    session["messages"].append({"role": "assistant", "content": reply_text})
    session["quota"] -= 1
    db.save_chat_session(session_id, session["messages"], session["context"], session["quota"], session["quota_date"])

    return ChatResponse(
        session_id=session_id,
        reply=reply_text,
        remaining_quota=session["quota"],
    )


# === 分享卡片 ===

@router.post("/card/generate", response_model=CardGenerateResponse)
async def generate_card(req: CardGenerateRequest, auth: bool = Depends(verify_api_key)):
    """生成分享卡片数据。"""
    from .card import generate_card as gen_card

    result = gen_card(req.card_type, req.data, req.style, req.nickname)
    return CardGenerateResponse(**result)
