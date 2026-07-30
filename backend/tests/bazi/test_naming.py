"""姓名测算测试。

验证 naming 包中各模块的正确性：
- wuge.py: 五格计算（天格/地格/人格/外格/总格）
- sancai.py: 三才配置分析
- analyzer.py: 综合分析器
"""

from fengshui.naming.wuge import calc_wuge, get_wuge_wuxing, get_kangxi_stroke
from fengshui.naming.sancai import analyze_sancai, get_sancai_advice
from fengshui.naming.analyzer import NamingAnalyzer, CHAR_WUXING


class TestWuge:
    """五格计算测试。"""

    def test_single_surname_single_name(self):
        """单姓单名五格计算。"""
        # 王(4画) + 明(8画)
        wuge = calc_wuge("王", "明")
        assert "tiange" in wuge
        assert "renge" in wuge
        assert "dige" in wuge
        assert "waige" in wuge
        assert "zonge" in wuge

    def test_single_surname_double_name(self):
        """单姓双名五格计算。"""
        # 王(4画) + 明华(8+14画)
        wuge = calc_wuge("王", "明华")
        assert wuge["tiange"]["number"] > 0
        assert wuge["renge"]["number"] > 0
        assert wuge["dige"]["number"] > 0
        assert wuge["waige"]["number"] > 0
        assert wuge["zonge"]["number"] > 0

    def test_wuge_structure(self):
        """五格结构完整。"""
        wuge = calc_wuge("李", "小明")
        for key in ["tiange", "renge", "dige", "waige", "zonge"]:
            assert "number" in wuge[key]
            assert "jixiong" in wuge[key]
            assert "description" in wuge[key]
            assert "wuxing" in wuge[key]

    def test_jixiong_valid(self):
        """吉凶标注有效。"""
        wuge = calc_wuge("张", "伟")
        for key in ["tiange", "renge", "dige", "waige", "zonge"]:
            assert wuge[key]["jixiong"] in ("吉", "半吉", "凶")

    def test_wuge_wuxing_valid(self):
        """五格五行有效。"""
        wuge = calc_wuge("王", "明")
        wuxing = get_wuge_wuxing(wuge)
        for key in ["tiange", "renge", "dige", "waige", "zonge"]:
            assert wuxing[key] in ("金", "木", "水", "火", "土")

    def test_tiange_formula(self):
        """天格 = 姓氏笔画 + 1（单姓）。"""
        # 王 = 4画，天格 = 4 + 1 = 5
        wuge = calc_wuge("王", "明")
        assert wuge["tiange"]["number"] == 5

    def test_renge_formula(self):
        """人格 = 姓氏笔画 + 名字第一字笔画。"""
        # 王(4) + 明(8) = 12
        wuge = calc_wuge("王", "明")
        assert wuge["renge"]["number"] == 12

    def test_zonge_formula(self):
        """总格 = 姓名总笔画。"""
        # 王(4) + 明(8) = 12
        wuge = calc_wuge("王", "明")
        assert wuge["zonge"]["number"] == 12

    def test_different_names_different_wuge(self):
        """不同名字五格不同。"""
        wuge1 = calc_wuge("王", "明")
        wuge2 = calc_wuge("王", "华")
        # 人格应不同（明8画 vs 华14画）
        assert wuge1["renge"]["number"] != wuge2["renge"]["number"]


class TestKangxiStroke:
    """康熙字典笔画测试。"""

    def test_common_chars(self):
        """常用字笔画正确。"""
        assert get_kangxi_stroke("王") == 4
        assert get_kangxi_stroke("明") == 8
        assert get_kangxi_stroke("华") == 14

    def test_unknown_char_default(self):
        """未知字返回默认笔画。"""
        strokes = get_kangxi_stroke("龘")  # 极生僻字
        assert strokes > 0

    def test_surname_strokes(self):
        """常见姓氏笔画。"""
        assert get_kangxi_stroke("李") == 7
        assert get_kangxi_stroke("张") == 11
        assert get_kangxi_stroke("刘") == 15


class TestSancai:
    """三才配置分析测试。"""

    def test_output_structure(self):
        """输出结构完整。"""
        result = analyze_sancai("木", "火", "土")
        assert "configuration" in result
        assert "jixiong" in result
        assert "description" in result
        assert "score" in result

    def test_jixiong_valid(self):
        """吉凶标注有效。"""
        result = analyze_sancai("木", "火", "土")
        assert result["jixiong"] in ("吉", "半吉", "凶")

    def test_score_range(self):
        """评分在 0-100 之间。"""
        combos = [
            ("木", "火", "土"), ("金", "水", "木"),
            ("火", "土", "金"), ("水", "木", "火"),
        ]
        for t, r, d in combos:
            result = analyze_sancai(t, r, d)
            assert 0 <= result["score"] <= 100

    def test_configuration_format(self):
        """三才配置格式正确。"""
        result = analyze_sancai("木", "火", "土")
        assert "木" in result["configuration"]
        assert "火" in result["configuration"]
        assert "土" in result["configuration"]

    def test_shunsheng_high_score(self):
        """顺生配置高分。"""
        # 木火土（木生火、火生土）
        result = analyze_sancai("木", "火", "土")
        assert result["score"] >= 60

    def test_ke_low_score(self):
        """相克配置低分。"""
        # 金木金（金克木）
        result = analyze_sancai("金", "木", "金")
        assert result["score"] <= 70


class TestSancaiAdvice:
    """三才建议测试。"""

    def test_ji_advice(self):
        """吉配置建议正面。"""
        advice = get_sancai_advice("吉", "木火土")
        assert isinstance(advice, list)

    def test_xiong_advice(self):
        """凶配置有化解建议。"""
        advice = get_sancai_advice("凶", "金木金")
        assert isinstance(advice, list)


class TestNamingAnalyzer:
    """NamingAnalyzer 综合分析器测试。"""

    def test_analyze_structure(self):
        """分析输出结构完整。"""
        analyzer = NamingAnalyzer()
        result = analyzer.analyze("王", "明华")

        assert "name" in result
        assert "surname" in result
        assert "given_name" in result
        assert "wuge" in result
        assert "sancai" in result
        assert "sancai_advice" in result
        assert "name_wuxing" in result
        assert "total_score" in result
        assert "evaluation" in result

    def test_name_field(self):
        """姓名字段正确。"""
        analyzer = NamingAnalyzer()
        result = analyzer.analyze("王", "明华")
        assert result["name"] == "王明华"
        assert result["surname"] == "王"
        assert result["given_name"] == "明华"

    def test_total_score_range(self):
        """综合评分在 0-100 之间。"""
        analyzer = NamingAnalyzer()
        names = [("王", "明"), ("李", "小红"), ("张", "伟"), ("刘", "美丽")]
        for surname, given in names:
            result = analyzer.analyze(surname, given)
            assert 0 <= result["total_score"] <= 100

    def test_evaluation_structure(self):
        """评价结构完整。"""
        analyzer = NamingAnalyzer()
        result = analyzer.analyze("王", "明华")
        ev = result["evaluation"]
        assert "level" in ev
        assert "summary" in ev
        assert "strengths" in ev
        assert "weaknesses" in ev
        assert ev["level"] in ("上佳", "良好", "中等", "一般", "不佳")

    def test_with_bazi(self):
        """带八字分析。"""
        from fengshui.bazi import BaZiEngine
        engine = BaZiEngine()
        bazi = engine.calculate("1990-05-15 14:30", True)

        analyzer = NamingAnalyzer()
        result = analyzer.analyze("王", "明华", bazi)
        assert result["bazi_match"] is not None
        assert "score" in result["bazi_match"]

    def test_without_bazi(self):
        """不带八字分析。"""
        analyzer = NamingAnalyzer()
        result = analyzer.analyze("王", "明华")
        assert result["bazi_match"] is None

    def test_name_wuxing_structure(self):
        """姓名五行分析结构。"""
        analyzer = NamingAnalyzer()
        result = analyzer.analyze("王", "明华")
        nw = result["name_wuxing"]
        assert "chars" in nw
        assert "count" in nw
        assert "dominant" in nw
        assert "missing" in nw

    def test_suggest_names(self):
        """起名建议功能。"""
        from fengshui.bazi import BaZiEngine
        engine = BaZiEngine()
        bazi = engine.calculate("1990-05-15 14:30", True)

        analyzer = NamingAnalyzer()
        suggestions = analyzer.suggest_names("王", bazi, 3)
        assert isinstance(suggestions, list)
        # 可能有也可能没有满足条件的建议
        for s in suggestions:
            assert "name" in s
            assert "char" in s
            assert "wuxing" in s
            assert "score" in s
            assert s["score"] >= 70

    def test_suggest_names_count(self):
        """起名建议数量限制。"""
        from fengshui.bazi import BaZiEngine
        engine = BaZiEngine()
        bazi = engine.calculate("1990-05-15 14:30", True)

        analyzer = NamingAnalyzer()
        suggestions = analyzer.suggest_names("王", bazi, 2)
        assert len(suggestions) <= 2


class TestCharWuxing:
    """汉字五行属性测试。"""

    def test_metal_chars(self):
        """金属性字。"""
        assert CHAR_WUXING["金"] == "金"
        assert CHAR_WUXING["铭"] == "金"
        assert CHAR_WUXING["锐"] == "金"

    def test_wood_chars(self):
        """木属性字。"""
        assert CHAR_WUXING["木"] == "木"
        assert CHAR_WUXING["林"] == "木"
        assert CHAR_WUXING["松"] == "木"

    def test_water_chars(self):
        """水属性字。"""
        assert CHAR_WUXING["水"] == "水"
        assert CHAR_WUXING["海"] == "水"
        assert CHAR_WUXING["浩"] == "水"

    def test_fire_chars(self):
        """火属性字。"""
        assert CHAR_WUXING["火"] == "火"
        assert CHAR_WUXING["明"] == "火"
        assert CHAR_WUXING["辉"] == "火"

    def test_earth_chars(self):
        """土属性字。"""
        assert CHAR_WUXING["土"] == "土"
        assert CHAR_WUXING["山"] == "土"
        assert CHAR_WUXING["安"] == "土"
