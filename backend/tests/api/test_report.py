"""API 报告接口测试。

验证 /report 返回分段结构、卡片类型完整。
"""

from fastapi.testclient import TestClient
from fengshui.api.main import app

client = TestClient(app)


class TestHealth:
    """健康检查。"""

    def test_health(self):
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "version" in data


class TestBaZiAPI:
    """八字 API 测试。"""

    def test_bazi_calc(self):
        response = client.post(
            "/api/v1/bazi",
            json={
                "birth_time": "1990-05-15 14:30",
                "is_male": True,
                "longitude": 116.4,
                "early_late_zi": True,
                "use_true_solar_time": False,
            },
            headers={"X-API-Key": "dev-key-1"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "four_pillars" in data
        assert "day_master" in data
        assert "wuxing_count" in data
        assert "dayun" in data
        assert len(data["rules_applied"]) > 0
        # 年柱庚午
        assert data["four_pillars"]["year"][0] == "庚"


class TestReportAPI:
    """报告 API 测试。"""

    def test_report_structure(self):
        """POST /report 返回分段结构化报告。"""
        response = client.post(
            "/api/v1/report",
            json={
                "birth_time": "1990-05-15 14:30",
                "is_male": True,
                "door_direction": "南",
                "longitude": 116.4,
            },
            headers={"X-API-Key": "dev-key-1"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "report_id" in data
        assert "summary" in data
        assert "cards" in data
        assert "rules_traced" in data

        # 卡片类型应包含至少一种
        card_types = [c["type"] for c in data["cards"]]
        assert len(card_types) > 0

    def test_report_summary(self):
        """报告摘要含headline和score。"""
        response = client.post(
            "/api/v1/report",
            json={
                "birth_time": "1990-05-15 14:30",
                "is_male": True,
                "door_direction": "南",
            },
            headers={"X-API-Key": "dev-key-1"},
        )
        data = response.json()
        assert "headline" in data["summary"]
        assert "score" in data["summary"]
        assert 0 <= data["summary"]["score"] <= 100

    def test_report_ask(self):
        """POST /report/{id}/ask 追问。"""
        # 先生成报告
        resp = client.post(
            "/api/v1/report",
            json={
                "birth_time": "1990-05-15 14:30",
                "is_male": True,
                "door_direction": "南",
            },
            headers={"X-API-Key": "dev-key-1"},
        )
        report_id = resp.json()["report_id"]

        # 追问
        ask_resp = client.post(
            f"/api/v1/report/{report_id}/ask",
            json={"question": "卧室在东南怎么办"},
            headers={"X-API-Key": "dev-key-1"},
        )
        assert ask_resp.status_code == 200
        data = ask_resp.json()
        assert "answer" in data
        assert len(data["answer"]) > 0

    def test_report_get(self):
        """GET /report/{id} 复看报告。"""
        # 先生成
        resp = client.post(
            "/api/v1/report",
            json={
                "birth_time": "1990-05-15 14:30",
                "is_male": True,
                "door_direction": "南",
            },
            headers={"X-API-Key": "dev-key-1"},
        )
        report_id = resp.json()["report_id"]

        # 复看
        get_resp = client.get(
            f"/api/v1/report/{report_id}",
            headers={"X-API-Key": "dev-key-1"},
        )
        assert get_resp.status_code == 200
        assert get_resp.json()["report_id"] == report_id

    def test_report_not_found(self):
        """GET /report/{id} 不存在。"""
        resp = client.get(
            "/api/v1/report/r_nonexistent",
            headers={"X-API-Key": "dev-key-1"},
        )
        assert resp.status_code == 404
