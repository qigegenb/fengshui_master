"""新增 API 路由集成测试。

验证所有新增端点的请求/响应：
- POST /fortune/daily — 每日运势
- POST /fortune/annual — 流年报告
- POST /compatibility — 合婚配对
- POST /date-selection — 择日选吉
- POST /naming/analyze — 姓名测算
- POST /naming/suggest — 起名建议
- POST /report/detailed — 年度详批
- POST /chat — AI 对话
- POST /card/generate — 分享卡片
"""

import pytest
from fastapi.testclient import TestClient
from fengshui.api.main import app, _rate_log

client = TestClient(app)
HEADERS = {"X-API-Key": "dev-key-1"}


@pytest.fixture(autouse=True)
def clear_rate_limit():
    """每个测试前清除限流记录。"""
    _rate_log.clear()
    yield
    _rate_log.clear()


class TestFortuneDailyAPI:
    """每日运势 API 测试。"""

    def test_basic_request(self):
        """基本请求返回 200。"""
        resp = client.post(
            "/api/v1/fortune/daily",
            json={"birth_time": "1990-05-15 14:30", "is_male": True},
            headers=HEADERS,
        )
        assert resp.status_code == 200

    def test_response_structure(self):
        """响应结构完整。"""
        resp = client.post(
            "/api/v1/fortune/daily",
            json={"birth_time": "1990-05-15 14:30", "is_male": True},
            headers=HEADERS,
        )
        data = resp.json()
        assert "date" in data
        assert "day_ganzhi" in data
        assert "score" in data
        assert "dimensions" in data
        assert "yi" in data
        assert "ji" in data
        assert "lucky_color" in data
        assert "lucky_number" in data
        assert "nobleman_direction" in data
        assert "summary" in data

    def test_with_target_date(self):
        """指定目标日期。"""
        resp = client.post(
            "/api/v1/fortune/daily",
            json={
                "birth_time": "1990-05-15 14:30",
                "is_male": True,
                "target_date": "2025-06-15",
            },
            headers=HEADERS,
        )
        assert resp.status_code == 200
        assert resp.json()["date"] == "2025-06-15"

    def test_score_range(self):
        """评分范围正确。"""
        resp = client.post(
            "/api/v1/fortune/daily",
            json={"birth_time": "1990-05-15 14:30", "is_male": True},
            headers=HEADERS,
        )
        data = resp.json()
        assert 0 <= data["score"] <= 100
        for dim in data["dimensions"].values():
            assert 0 <= dim <= 100

    def test_female(self):
        """女命请求。"""
        resp = client.post(
            "/api/v1/fortune/daily",
            json={"birth_time": "1992-08-20 08:00", "is_male": False},
            headers=HEADERS,
        )
        assert resp.status_code == 200

    def test_invalid_birth_time(self):
        """无效出生时间抛出异常或返回错误。"""
        import pytest
        with pytest.raises(Exception):
            client.post(
                "/api/v1/fortune/daily",
                json={"birth_time": "invalid", "is_male": True},
                headers=HEADERS,
            )


class TestFortuneAnnualAPI:
    """流年运势 API 测试。"""

    def test_basic_request(self):
        """基本请求返回 200。"""
        resp = client.post(
            "/api/v1/fortune/annual",
            json={"birth_time": "1990-05-15 14:30", "is_male": True},
            headers=HEADERS,
        )
        assert resp.status_code == 200

    def test_response_structure(self):
        """响应结构完整。"""
        resp = client.post(
            "/api/v1/fortune/annual",
            json={"birth_time": "1990-05-15 14:30", "is_male": True, "target_year": 2025},
            headers=HEADERS,
        )
        data = resp.json()
        assert "year" in data
        assert "liunian_ganzhi" in data
        assert "year_score" in data
        assert "keywords" in data
        assert "monthly_scores" in data
        assert "taisui" in data
        assert "warnings" in data
        assert "decade_trend" in data

    def test_with_target_year(self):
        """指定目标年份。"""
        resp = client.post(
            "/api/v1/fortune/annual",
            json={"birth_time": "1990-05-15 14:30", "is_male": True, "target_year": 2026},
            headers=HEADERS,
        )
        assert resp.status_code == 200
        assert resp.json()["year"] == 2026

    def test_monthly_scores_count(self):
        """月度评分12个。"""
        resp = client.post(
            "/api/v1/fortune/annual",
            json={"birth_time": "1990-05-15 14:30", "is_male": True},
            headers=HEADERS,
        )
        assert len(resp.json()["monthly_scores"]) == 12


class TestCompatibilityAPI:
    """合婚配对 API 测试。"""

    def test_basic_request(self):
        """基本请求返回 200。"""
        resp = client.post(
            "/api/v1/compatibility",
            json={
                "male_birth_time": "1990-05-15 14:30",
                "female_birth_time": "1992-08-20 08:00",
            },
            headers=HEADERS,
        )
        assert resp.status_code == 200

    def test_response_structure(self):
        """响应结构完整。"""
        resp = client.post(
            "/api/v1/compatibility",
            json={
                "male_birth_time": "1990-05-15 14:30",
                "female_birth_time": "1992-08-20 08:00",
            },
            headers=HEADERS,
        )
        data = resp.json()
        assert "total_score" in data
        assert "dimensions" in data
        assert "summary" in data
        assert "advice" in data
        assert "male_info" in data
        assert "female_info" in data

    def test_five_dimensions(self):
        """包含五个维度。"""
        resp = client.post(
            "/api/v1/compatibility",
            json={
                "male_birth_time": "1990-05-15 14:30",
                "female_birth_time": "1992-08-20 08:00",
            },
            headers=HEADERS,
        )
        assert len(resp.json()["dimensions"]) == 5

    def test_score_range(self):
        """评分范围正确。"""
        resp = client.post(
            "/api/v1/compatibility",
            json={
                "male_birth_time": "1990-05-15 14:30",
                "female_birth_time": "1992-08-20 08:00",
            },
            headers=HEADERS,
        )
        data = resp.json()
        assert 0 <= data["total_score"] <= 100


class TestDateSelectionAPI:
    """择日选吉 API 测试。"""

    def test_basic_request(self):
        """基本请求返回 200。"""
        resp = client.post(
            "/api/v1/date-selection",
            json={
                "birth_time": "1990-05-15 14:30",
                "is_male": True,
                "event_type": "搬家",
            },
            headers=HEADERS,
        )
        assert resp.status_code == 200

    def test_response_structure(self):
        """响应结构完整。"""
        resp = client.post(
            "/api/v1/date-selection",
            json={
                "birth_time": "1990-05-15 14:30",
                "is_male": True,
                "event_type": "搬家",
                "start_date": "2025-06-01",
                "days": 30,
            },
            headers=HEADERS,
        )
        data = resp.json()
        assert "event_type" in data
        assert "user_shengxiao" in data
        assert "date_range" in data
        assert "recommended_dates" in data
        assert "total_auspicious" in data
        assert "event_advice" in data

    def test_all_event_types(self):
        """所有事项类型可用。"""
        events = ["搬家", "开业", "婚嫁", "动土", "出行", "祈福", "纳财", "安床"]
        for event in events:
            resp = client.post(
                "/api/v1/date-selection",
                json={
                    "birth_time": "1990-05-15 14:30",
                    "is_male": True,
                    "event_type": event,
                },
                headers=HEADERS,
            )
            assert resp.status_code == 200, f"Event {event} failed"


class TestNamingAPI:
    """姓名测算 API 测试。"""

    def test_analyze_basic(self):
        """姓名分析基本请求。"""
        resp = client.post(
            "/api/v1/naming/analyze",
            json={"surname": "王", "given_name": "明华"},
            headers=HEADERS,
        )
        assert resp.status_code == 200

    def test_analyze_structure(self):
        """姓名分析响应结构。"""
        resp = client.post(
            "/api/v1/naming/analyze",
            json={"surname": "王", "given_name": "明华"},
            headers=HEADERS,
        )
        data = resp.json()
        assert "name" in data
        assert "wuge" in data
        assert "sancai" in data
        assert "total_score" in data
        assert "evaluation" in data

    def test_analyze_with_bazi(self):
        """带八字的姓名分析。"""
        resp = client.post(
            "/api/v1/naming/analyze",
            json={
                "surname": "王",
                "given_name": "明华",
                "birth_time": "1990-05-15 14:30",
                "is_male": True,
            },
            headers=HEADERS,
        )
        assert resp.status_code == 200
        assert resp.json()["bazi_match"] is not None

    def test_suggest_basic(self):
        """起名建议基本请求。"""
        resp = client.post(
            "/api/v1/naming/suggest",
            json={"surname": "王", "birth_time": "1990-05-15 14:30", "is_male": True},
            headers=HEADERS,
        )
        assert resp.status_code == 200

    def test_suggest_structure(self):
        """起名建议响应结构。"""
        resp = client.post(
            "/api/v1/naming/suggest",
            json={"surname": "王", "birth_time": "1990-05-15 14:30", "is_male": True, "count": 3},
            headers=HEADERS,
        )
        data = resp.json()
        assert "surname" in data
        assert "suggestions" in data
        assert "favorable_elements" in data
        assert len(data["suggestions"]) <= 3


class TestDetailedReportAPI:
    """年度详批报告 API 测试。"""

    def test_basic_request(self):
        """基本请求返回 200。"""
        resp = client.post(
            "/api/v1/report/detailed",
            json={"birth_time": "1990-05-15 14:30", "is_male": True},
            headers=HEADERS,
        )
        assert resp.status_code == 200

    def test_response_structure(self):
        """响应结构完整。"""
        resp = client.post(
            "/api/v1/report/detailed",
            json={"birth_time": "1990-05-15 14:30", "is_male": True, "target_year": 2025},
            headers=HEADERS,
        )
        data = resp.json()
        assert "report_id" in data
        assert "bazi_info" in data
        assert "geju" in data
        assert "yongshen" in data
        assert "dayun_analysis" in data
        assert "liunian_analysis" in data
        assert "summary" in data

    def test_geju_info(self):
        """格局信息完整。"""
        resp = client.post(
            "/api/v1/report/detailed",
            json={"birth_time": "1990-05-15 14:30", "is_male": True},
            headers=HEADERS,
        )
        data = resp.json()
        geju = data["geju"]
        assert "ge_name" in geju
        assert "ge_level" in geju
        # yongshen 为顶层字段（与 geju 平级），前端 report-detailed 页按此消费
        assert "yongshen" in data


class TestChatAPI:
    """AI 对话 API 测试。"""

    def test_basic_request(self):
        """基本请求返回 200。"""
        resp = client.post(
            "/api/v1/chat",
            json={"message": "今天运势如何？"},
            headers=HEADERS,
        )
        assert resp.status_code == 200

    def test_response_structure(self):
        """响应结构完整。"""
        resp = client.post(
            "/api/v1/chat",
            json={"message": "你好"},
            headers=HEADERS,
        )
        data = resp.json()
        assert "session_id" in data
        assert "reply" in data
        assert "remaining_quota" in data

    def test_session_continuity(self):
        """会话连续性。"""
        resp1 = client.post(
            "/api/v1/chat",
            json={"message": "你好"},
            headers=HEADERS,
        )
        session_id = resp1.json()["session_id"]

        resp2 = client.post(
            "/api/v1/chat",
            json={"session_id": session_id, "message": "继续"},
            headers=HEADERS,
        )
        assert resp2.json()["session_id"] == session_id

    def test_quota_decreases(self):
        """配额递减。"""
        resp1 = client.post(
            "/api/v1/chat",
            json={"message": "问题1"},
            headers=HEADERS,
        )
        q1 = resp1.json()["remaining_quota"]

        session_id = resp1.json()["session_id"]
        resp2 = client.post(
            "/api/v1/chat",
            json={"session_id": session_id, "message": "问题2"},
            headers=HEADERS,
        )
        q2 = resp2.json()["remaining_quota"]
        assert q2 < q1


class TestCardGenerateAPI:
    """分享卡片 API 测试。"""

    def test_mingge_card(self):
        """命格卡片生成。"""
        resp = client.post(
            "/api/v1/card/generate",
            json={
                "card_type": "mingge",
                "data": {"day_master": "甲", "score": 75},
            },
            headers=HEADERS,
        )
        assert resp.status_code == 200

    def test_response_structure(self):
        """响应结构完整。"""
        resp = client.post(
            "/api/v1/card/generate",
            json={
                "card_type": "fortune",
                "data": {"score": 80, "summary": "大吉"},
                "nickname": "测试用户",
            },
            headers=HEADERS,
        )
        data = resp.json()
        assert "card_type" in data
        assert "title" in data
        assert "data" in data
        assert "style_config" in data

    def test_all_card_types(self):
        """所有卡片类型可用。"""
        card_types = ["mingge", "hehun", "fortune"]
        for ct in card_types:
            resp = client.post(
                "/api/v1/card/generate",
                json={"card_type": ct, "data": {"score": 70}},
                headers=HEADERS,
            )
            assert resp.status_code == 200, f"Card type {ct} failed"


class TestMarriageTimingAPI:
    """姻缘时机预测 API 测试。"""

    def test_basic_request(self):
        """基本请求返回 200。"""
        resp = client.post(
            "/api/v1/marriage/timing",
            json={"birth_time": "1990-05-15 14:30", "is_male": True},
            headers=HEADERS,
        )
        assert resp.status_code == 200

    def test_response_structure(self):
        """响应结构完整（含大白话字段）。"""
        resp = client.post(
            "/api/v1/marriage/timing",
            json={"birth_time": "1990-05-15 14:30", "is_male": True},
            headers=HEADERS,
        )
        data = resp.json()
        for key in (
            "spouse_star", "spouse_palace", "natal_analysis",
            "yearly_predictions", "best_years",
            "natal_reading", "summary", "advice", "year_comments",
        ):
            assert key in data, f"缺少字段 {key}"

    def test_female_request(self):
        """女命请求返回 200 且配偶星为官星。"""
        resp = client.post(
            "/api/v1/marriage/timing",
            json={"birth_time": "1992-08-20 08:00", "is_male": False},
            headers=HEADERS,
        )
        assert resp.status_code == 200
        assert resp.json()["spouse_star"] in ("正官", "七杀")

    def test_yearly_predictions(self):
        """逐年预测 12 条且评分合法。"""
        resp = client.post(
            "/api/v1/marriage/timing",
            json={"birth_time": "1990-05-15 14:30", "is_male": True},
            headers=HEADERS,
        )
        preds = resp.json()["yearly_predictions"]
        assert len(preds) == 12
        for p in preds:
            assert 0 <= p["score"] <= 100

    def test_fallback_texts_present(self):
        """大白话/兜底文案字段非空。"""
        resp = client.post(
            "/api/v1/marriage/timing",
            json={"birth_time": "1990-05-15 14:30", "is_male": True},
            headers=HEADERS,
        )
        data = resp.json()
        assert data["natal_reading"]
        assert data["summary"]
        assert isinstance(data["advice"], list) and len(data["advice"]) > 0


class TestAuthRequired:
    """认证测试。"""

    def test_invalid_api_key(self):
        """无效 API Key 返回 401。"""
        resp = client.post(
            "/api/v1/fortune/daily",
            json={"birth_time": "1990-05-15 14:30", "is_male": True},
            headers={"X-API-Key": "invalid-key"},
        )
        assert resp.status_code == 401

    def test_no_api_key_allowed(self):
        """无 API Key 开发模式放行。"""
        resp = client.post(
            "/api/v1/fortune/daily",
            json={"birth_time": "1990-05-15 14:30", "is_male": True},
        )
        assert resp.status_code == 200
