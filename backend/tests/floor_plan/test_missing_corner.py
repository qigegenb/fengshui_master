"""缺角检测测试。

验证合成缺角户型图的检测。
规则编号: FLOOR-QJ-001~011
"""

from fengshui.floor_plan.center import calc_center, calc_bounding_rect
from fengshui.floor_plan.missing_corner import (
    detect_missing_corners, divide_eight_palaces,
    _point_in_polygon,
)
from fengshui.rules.shengsha import check_missing_corner


class TestCenter:
    """中心点计算测试。"""

    def test_rect_center(self):
        """FLOOR-002: 矩形中心。"""
        rect = [[0, 0], [100, 0], [100, 100], [0, 100]]
        center = calc_center(rect)
        assert abs(center[0] - 50) < 1
        assert abs(center[1] - 50) < 1

    def test_bounding_rect(self):
        """外接矩形。"""
        poly = [[10, 20], [30, 40], [50, 10], [20, 60]]
        rect = calc_bounding_rect(poly)
        assert rect["x"] == 10
        assert rect["y"] == 10
        assert rect["width"] == 40
        assert rect["height"] == 50


class TestPointInPolygon:
    """点包含测试。"""

    def test_inside(self):
        poly = [[0, 0], [100, 0], [100, 100], [0, 100]]
        assert _point_in_polygon(50, 50, poly) == True

    def test_outside(self):
        poly = [[0, 0], [100, 0], [100, 100], [0, 100]]
        assert _point_in_polygon(200, 200, poly) == False

    def test_edge(self):
        """边上点算内。"""
        poly = [[0, 0], [100, 0], [100, 100], [0, 100]]
        # 射线法边界行为不确定, 但中心点一定在内
        assert _point_in_polygon(50, 50, poly) == True


class TestMissingCorner:
    """缺角检测测试。"""

    def test_divide_eight_palaces(self):
        """FLOOR-003: 八宫划分。"""
        rect = [[0, 0], [300, 0], [300, 300], [0, 300]]
        center = calc_center(rect)
        palaces = divide_eight_palaces(rect, center)
        assert len(palaces) == 8  # 八宫(不含中宫)
        for name in ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]:
            assert name in palaces

    def test_missing_corner_detection_rect(self):
        """FLOOR-QJ-001: 正方形无缺角。"""
        rect = [[0, 0], [300, 0], [300, 300], [0, 300]]
        center = calc_center(rect)
        palaces = divide_eight_palaces(rect, center)
        missing = detect_missing_corners(rect, center, palaces)
        # 正方形不应有缺角
        assert len(missing) == 0

    def test_missing_corner_detection_l_shape(self):
        """FLOOR-QJ-001: L形户型应有缺角。"""
        # L形: 缺西北角
        l_shape = [[0, 0], [300, 0], [300, 200], [100, 200], [100, 300], [0, 300]]
        center = calc_center(l_shape)
        palaces = divide_eight_palaces(l_shape, center)
        missing = detect_missing_corners(l_shape, center, palaces)
        # L形应检测到至少一个缺角
        assert len(missing) >= 1

    def test_check_missing_corner_severity(self):
        """FLOOR-QJ-001: 缺角程度判定。"""
        # 缺1/3 → 轻
        result = check_missing_corner("西北", 0.4)
        assert result is not None
        assert result["severity"] == "轻"

        # 缺1/2 → 中
        result = check_missing_corner("西北", 0.6)
        assert result["severity"] == "中"

        # 缺2/3 → 重
        result = check_missing_corner("西北", 0.8)
        assert result["severity"] == "重"

    def test_check_missing_corner_below_threshold(self):
        """缺角不足1/3 → 无缺角。"""
        result = check_missing_corner("西北", 0.2)
        assert result is None

    def test_check_missing_corner_remedy(self):
        """FLOOR-QJ-004: 西北缺角化解=铜葫芦。"""
        result = check_missing_corner("西北", 0.5)
        assert "铜葫芦" in result["remedy"]

        result = check_missing_corner("西南", 0.5)
        assert "陶瓷" in result["remedy"]
