"""分享卡片数据服务。

生成卡片结构化数据，前端用 Canvas 渲染。
支持三种卡片：命格卡片、合婚卡片、运势卡片。

对应 PRD 2.4 分享卡片生成
"""

import uuid
from datetime import datetime


# 卡片风格配置
STYLE_CONFIGS = {
    "shuimo": {
        "name": "水墨风",
        "background": "#F5F5DC",
        "primary_color": "#2F4F4F",
        "secondary_color": "#8B4513",
        "accent_color": "#FFD700",
        "font_title": "思源宋体",
        "font_body": "思源黑体",
        "texture": "ink_wash",
    },
    "guochao": {
        "name": "国潮风",
        "background": "#1A1A2E",
        "primary_color": "#E94560",
        "secondary_color": "#FFD700",
        "accent_color": "#0F3460",
        "font_title": "思源宋体",
        "font_body": "思源黑体",
        "texture": "traditional_pattern",
    },
    "jianyue": {
        "name": "简约风",
        "background": "#FFFFFF",
        "primary_color": "#333333",
        "secondary_color": "#666666",
        "accent_color": "#8B4513",
        "font_title": "思源黑体",
        "font_body": "思源黑体",
        "texture": "none",
    },
}

# 卡片尺寸
CARD_SIZES = {
    "pengyouquan": {"width": 750, "height": 1334, "name": "朋友圈"},
    "weixin": {"width": 750, "height": 950, "name": "微信对话"},
}


def generate_card(card_type: str, data: dict, style: str = "shuimo", nickname: str | None = None) -> dict:
    """生成分享卡片数据。

    Args:
        card_type: 卡片类型 (mingge/hehun/yunshi/nianduxiangpi)
        data: 卡片数据
        style: 风格 (shuimo/guochao/jianyue)
        nickname: 用户昵称

    Returns:
        卡片结构化数据
    """
    style_config = STYLE_CONFIGS.get(style, STYLE_CONFIGS["shuimo"])

    if card_type == "mingge":
        return _generate_mingge_card(data, style_config, nickname)
    elif card_type == "hehun":
        return _generate_hehun_card(data, style_config, nickname)
    elif card_type == "yunshi":
        return _generate_yunshi_card(data, style_config, nickname)
    elif card_type == "nianduxiangpi":
        return _generate_nianduxiangpi_card(data, style_config, nickname)
    else:
        return _generate_generic_card(card_type, data, style_config, nickname)


def _generate_mingge_card(data: dict, style_config: dict, nickname: str | None) -> dict:
    """生成命格卡片。

    包含：五行雷达图数据 + 命格关键词
    """
    wuxing_count = data.get("wuxing_count", {})
    day_master = data.get("day_master", "")
    day_master_element = data.get("day_master_element", "")
    strength = data.get("strength", "")
    ge_name = data.get("ge_name", "")

    # 命格关键词
    keywords = []
    if day_master_element:
        keywords.append(f"{day_master_element}命")
    if strength:
        keywords.append(f"日主{strength}")
    if ge_name:
        keywords.append(ge_name)

    # 五行雷达图数据（归一化到0-100）
    total = sum(wuxing_count.values()) if wuxing_count else 1
    radar_data = {
        wx: int((count / total) * 100) if total > 0 else 0
        for wx, count in wuxing_count.items()
    }

    # 一句话点评
    comment = _generate_mingge_comment(day_master_element, strength, ge_name)

    return {
        "card_type": "mingge",
        "card_id": f"card_{uuid.uuid4().hex[:8]}",
        "title": "我的命格",
        "data": {
            "nickname": nickname or "命主",
            "day_master": day_master,
            "day_master_element": day_master_element,
            "strength": strength,
            "ge_name": ge_name,
            "keywords": keywords,
            "radar_data": radar_data,
            "comment": comment,
        },
        "style_config": style_config,
        "qr_code_url": "/api/v1/qrcode/miniapp",
        "size": CARD_SIZES["pengyouquan"],
    }


def _generate_hehun_card(data: dict, style_config: dict, nickname: str | None) -> dict:
    """生成合婚卡片。

    包含：双方匹配度 + 五行雷达图对比 + 一句话点评
    """
    total_score = data.get("total_score", 0)
    male_info = data.get("male_info", {})
    female_info = data.get("female_info", {})
    summary = data.get("summary", "")

    # 匹配度等级
    if total_score >= 85:
        level = "天作之合"
        level_color = "#FFD700"
    elif total_score >= 70:
        level = "良缘佳配"
        level_color = "#90EE90"
    elif total_score >= 55:
        level = "中等婚配"
        level_color = "#87CEEB"
    else:
        level = "需多磨合"
        level_color = "#DDA0DD"

    # 一句话点评
    comment = _generate_hehun_comment(total_score, male_info, female_info)

    return {
        "card_type": "hehun",
        "card_id": f"card_{uuid.uuid4().hex[:8]}",
        "title": "八字合婚",
        "data": {
            "total_score": total_score,
            "level": level,
            "level_color": level_color,
            "male": {
                "name": male_info.get("shengxiao", "") + "男",
                "element": male_info.get("day_master_element", ""),
                "nayin": male_info.get("nayin", ""),
            },
            "female": {
                "name": female_info.get("shengxiao", "") + "女",
                "element": female_info.get("day_master_element", ""),
                "nayin": female_info.get("nayin", ""),
            },
            "comment": comment,
            "summary": summary,
        },
        "style_config": style_config,
        "qr_code_url": "/api/v1/qrcode/miniapp",
        "size": CARD_SIZES["pengyouquan"],
    }


def _generate_yunshi_card(data: dict, style_config: dict, nickname: str | None) -> dict:
    """生成运势卡片。

    包含：今日/本月运势评分 + 四维雷达图
    """
    score = data.get("score", 0)
    dimensions = data.get("dimensions", {})
    date_str = data.get("date", datetime.now().strftime("%Y-%m-%d"))
    day_ganzhi = data.get("day_ganzhi", "")
    yi = data.get("yi", [])
    ji = data.get("ji", [])
    lucky_color = data.get("lucky_color", "")
    lucky_number = data.get("lucky_number", 0)

    # 运势等级
    if score >= 80:
        level = "大吉"
        level_color = "#FFD700"
    elif score >= 65:
        level = "中吉"
        level_color = "#90EE90"
    elif score >= 50:
        level = "小吉"
        level_color = "#87CEEB"
    elif score >= 35:
        level = "小凶"
        level_color = "#DDA0DD"
    else:
        level = "大凶"
        level_color = "#FF6B6B"

    return {
        "card_type": "yunshi",
        "card_id": f"card_{uuid.uuid4().hex[:8]}",
        "title": "今日运势",
        "data": {
            "nickname": nickname or "命主",
            "date": date_str,
            "day_ganzhi": day_ganzhi,
            "score": score,
            "level": level,
            "level_color": level_color,
            "dimensions": dimensions,
            "yi": yi[:3],  # 最多显示3个
            "ji": ji[:3],
            "lucky_color": lucky_color,
            "lucky_number": lucky_number,
        },
        "style_config": style_config,
        "qr_code_url": "/api/v1/qrcode/miniapp",
        "size": CARD_SIZES["weixin"],
    }


def _generate_generic_card(card_type: str, data: dict, style_config: dict, nickname: str | None) -> dict:
    """生成通用卡片。"""
    return {
        "card_type": card_type,
        "card_id": f"card_{uuid.uuid4().hex[:8]}",
        "title": data.get("title", "分享卡片"),
        "data": data,
        "style_config": style_config,
        "qr_code_url": "/api/v1/qrcode/miniapp",
        "size": CARD_SIZES["pengyouquan"],
    }


def _generate_mingge_comment(element: str, strength: str, ge_name: str) -> str:
    """生成命格点评。"""
    element_traits = {
        "金": "刚毅果断，重义轻财",
        "木": "仁慈宽厚，积极向上",
        "水": "聪慧灵活，智谋过人",
        "火": "热情奔放，光明磊落",
        "土": "厚重诚信，稳健踏实",
    }

    trait = element_traits.get(element, "性格独特")

    if strength == "偏旺":
        strength_desc = "精力充沛，可担大任"
    elif strength == "偏弱":
        strength_desc = "心思细腻，善借外力"
    else:
        strength_desc = "中庸平和，进退有度"

    return f"{trait}，{strength_desc}"


def _generate_hehun_comment(score: int, male_info: dict, female_info: dict) -> str:
    """生成合婚点评。"""
    male_element = male_info.get("day_master_element", "")
    female_element = female_info.get("day_master_element", "")

    if score >= 85:
        return f"{male_element}{female_element}相合，天作之合，百年好合"
    elif score >= 70:
        return f"{male_element}{female_element}相配，良缘佳偶，琴瑟和鸣"
    elif score >= 55:
        return f"{male_element}{female_element}相济，互敬互爱，白头偕老"
    else:
        return f"{male_element}{female_element}需磨合，用心经营，可成佳话"


def _generate_nianduxiangpi_card(data: dict, style_config: dict, nickname: str | None) -> dict:
    """生成年度详批分享卡片。

    包含：年度评分 + 格局信息 + 四维运势 + 关键词 + 总结摘要
    """
    year_score = data.get("year_score", 0)
    ge_name = data.get("ge_name", "")
    ge_level = data.get("ge_level", "")
    yongshen = data.get("yongshen", "")
    year = data.get("year", datetime.now().year)
    liunian_ganzhi = data.get("liunian_ganzhi", "")
    base_tone = data.get("base_tone", "")
    keywords = data.get("keywords", [])
    summary = data.get("summary", "")
    dimensions = data.get("dimensions", {})

    # 运势等级
    if year_score >= 80:
        level = "大吉"
    elif year_score >= 65:
        level = "中吉"
    elif year_score >= 50:
        level = "小吉"
    elif year_score >= 35:
        level = "小凶"
    else:
        level = "大凶"

    # 四维运势（从 summary 或默认值提取）
    four_dims = {
        "career": dimensions.get("career", "稳中求进"),
        "wealth": dimensions.get("wealth", "正财平稳"),
        "love": dimensions.get("love", "和谐稳定"),
        "health": dimensions.get("health", "注意养生"),
    }

    # 截取摘要（最多 80 字）
    summary_short = summary[:80] + "..." if len(summary) > 80 else summary

    return {
        "card_type": "nianduxiangpi",
        "card_id": f"card_{uuid.uuid4().hex[:8]}",
        "title": f"{year}年度详批",
        "data": {
            "nickname": nickname or "命主",
            "year": year,
            "liunian_ganzhi": liunian_ganzhi,
            "year_score": year_score,
            "level": level,
            "ge_name": ge_name,
            "ge_level": ge_level,
            "yongshen": yongshen,
            "base_tone": base_tone,
            "keywords": keywords[:4],
            "dimensions": four_dims,
            "summary": summary_short,
        },
        "style_config": style_config,
        "qr_code_url": "/api/v1/qrcode/miniapp",
        "size": CARD_SIZES["pengyouquan"],
    }
