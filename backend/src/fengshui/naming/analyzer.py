"""姓名综合分析器。

综合五格、三才、八字喜用神进行姓名分析。
"""

from .wuge import calc_wuge, get_wuge_wuxing, get_kangxi_stroke
from .sancai import analyze_sancai, get_sancai_advice

# 汉字五行属性（常用字）
CHAR_WUXING = {
    # 金属性
    "金": "金", "银": "金", "铜": "金", "铁": "金", "钢": "金",
    "鑫": "金", "铭": "金", "锐": "金", "锋": "金", "钧": "金",
    "锦": "金", "铃": "金", "钊": "金", "钏": "金", "钗": "金",
    "刚": "金", "利": "金", "剑": "金", "创": "金", "初": "金",
    "瑞": "金", "祥": "金", "诚": "金", "信": "金", "义": "金",
    # 木属性
    "木": "木", "林": "木", "森": "木", "树": "木", "松": "木",
    "柏": "木", "柳": "木", "桃": "木", "梅": "木", "兰": "木",
    "竹": "木", "菊": "木", "荷": "木", "莲": "木", "花": "木",
    "荣": "木", "华": "木", "芳": "木", "英": "木", "茂": "木",
    "春": "木", "东": "木", "青": "木", "绿": "木", "仁": "木",
    # 水属性
    "水": "水", "江": "水", "河": "水", "湖": "水", "海": "水",
    "洋": "水", "泉": "水", "溪": "水", "涛": "水", "波": "水",
    "浩": "水", "涵": "水", "清": "水", "洁": "水", "润": "水",
    "雨": "水", "雪": "水", "云": "水", "露": "水", "霜": "水",
    "北": "水", "黑": "水", "玄": "水", "智": "水", "慧": "水",
    # 火属性
    "火": "火", "炎": "火", "焱": "火", "灿": "火", "烂": "火",
    "光": "火", "明": "火", "亮": "火", "辉": "火", "耀": "火",
    "红": "火", "赤": "火", "朱": "火", "丹": "火", "彤": "火",
    "夏": "火", "南": "火", "丙": "火", "丁": "火", "礼": "火",
    "晴": "火", "暖": "火", "热": "火", "熙": "火", "烨": "火",
    # 土属性
    "土": "土", "地": "土", "山": "土", "石": "土", "岩": "土",
    "峰": "土", "岭": "土", "崖": "土", "岗": "土", "丘": "土",
    "田": "土", "园": "土", "圃": "土", "坤": "土", "垣": "土",
    "中": "土", "黄": "土", "玉": "土", "宝": "土", "珍": "土",
    "安": "土", "宁": "土", "定": "土", "稳": "土", "信": "土",
}


class NamingAnalyzer:
    """姓名分析器。"""

    def analyze(self, surname: str, given_name: str, bazi_result: dict | None = None) -> dict:
        """综合姓名分析。

        Args:
            surname: 姓氏
            given_name: 名字
            bazi_result: 八字分析结果（可选，用于喜用神匹配）

        Returns:
            综合分析报告
        """
        full_name = surname + given_name

        # 1. 五格分析
        wuge = calc_wuge(surname, given_name)

        # 2. 三才分析
        wuge_wuxing = get_wuge_wuxing(wuge)
        sancai = analyze_sancai(
            wuge_wuxing["tiange"],
            wuge_wuxing["renge"],
            wuge_wuxing["dige"],
        )
        sancai_advice = get_sancai_advice(sancai["jixiong"], sancai["configuration"])

        # 3. 姓名五行分析
        name_wuxing = self._analyze_name_wuxing(full_name)

        # 4. 八字喜用神匹配（如果提供了八字）
        bazi_match = None
        if bazi_result:
            bazi_match = self._match_bazi(name_wuxing, bazi_result)

        # 5. 综合评分
        total_score = self._calc_total_score(wuge, sancai, bazi_match)

        # 6. 综合评价
        evaluation = self._generate_evaluation(total_score, wuge, sancai, bazi_match)

        return {
            "name": full_name,
            "surname": surname,
            "given_name": given_name,
            "wuge": wuge,
            "sancai": sancai,
            "sancai_advice": sancai_advice,
            "name_wuxing": name_wuxing,
            "bazi_match": bazi_match,
            "total_score": total_score,
            "evaluation": evaluation,
        }

    def suggest_names(self, surname: str, bazi_result: dict, count: int = 5) -> list[dict]:
        """基于八字喜用神推荐名字。

        Args:
            surname: 姓氏
            bazi_result: 八字分析结果
            count: 推荐数量

        Returns:
            推荐名字列表
        """
        favorable = bazi_result.get("favorable_elements", [])
        if not favorable:
            return []

        # 根据喜用神筛选合适五行的字
        candidates = []
        for char, wuxing in CHAR_WUXING.items():
            if wuxing in favorable:
                # 简单组合测试
                test_name = surname + char
                analysis = self.analyze(surname, char, bazi_result)
                if analysis["total_score"] >= 70:
                    candidates.append({
                        "name": test_name,
                        "char": char,
                        "wuxing": wuxing,
                        "score": analysis["total_score"],
                        "wuge_summary": self._wuge_summary(analysis["wuge"]),
                    })

        # 按分数排序
        candidates.sort(key=lambda x: x["score"], reverse=True)
        return candidates[:count]

    def _analyze_name_wuxing(self, name: str) -> dict:
        """分析姓名各字的五行。"""
        chars_wuxing = []
        wuxing_count = {"金": 0, "木": 0, "水": 0, "火": 0, "土": 0}

        for char in name:
            wx = CHAR_WUXING.get(char, "")
            if not wx:
                # 根据笔画数估算五行
                strokes = get_kangxi_stroke(char)
                wx = self._strokes_to_wuxing(strokes)
            chars_wuxing.append({"char": char, "wuxing": wx})
            if wx in wuxing_count:
                wuxing_count[wx] += 1

        # 找出最旺和最弱的五行
        sorted_wx = sorted(wuxing_count.items(), key=lambda x: x[1], reverse=True)
        dominant = sorted_wx[0][0] if sorted_wx[0][1] > 0 else ""
        missing = [wx for wx, count in sorted_wx if count == 0]

        return {
            "chars": chars_wuxing,
            "count": wuxing_count,
            "dominant": dominant,
            "missing": missing,
        }

    def _match_bazi(self, name_wuxing: dict, bazi_result: dict) -> dict:
        """姓名五行与八字喜用神匹配度。"""
        favorable = bazi_result.get("favorable_elements", [])
        if not favorable:
            return {"score": 50, "detail": "无喜用神信息"}

        name_count = name_wuxing.get("count", {})
        favorable_count = sum(name_count.get(wx, 0) for wx in favorable)
        total_chars = len(name_wuxing.get("chars", []))

        if total_chars == 0:
            return {"score": 50, "detail": "姓名信息不完整"}

        # 匹配度 = 喜用神五行字数 / 总字数
        match_ratio = favorable_count / total_chars
        score = int(50 + match_ratio * 50)

        # 检查是否包含忌神
        day_master_element = bazi_result.get("day_master_element", "")
        strength = bazi_result.get("strength", "")
        unfavorable = []
        if strength == "偏旺":
            # 旺则忌同类和生我
            unfavorable = [day_master_element]
        elif strength == "偏弱":
            # 弱则忌克我和我生
            from ..bazi.wuxing import KE, SHENG
            ke_wo = next((k for k, v in KE.items() if v == day_master_element), "")
            unfavorable = [ke_wo, SHENG.get(day_master_element, "")]

        has_unfavorable = any(name_count.get(wx, 0) > 0 for wx in unfavorable if wx)
        if has_unfavorable:
            score -= 15

        detail = f"姓名中喜用神五行占比{match_ratio:.0%}"
        if has_unfavorable:
            detail += "，但含有忌神五行"

        return {
            "score": max(0, min(100, score)),
            "favorable_elements": favorable,
            "unfavorable_elements": unfavorable,
            "match_ratio": match_ratio,
            "detail": detail,
        }

    def _calc_total_score(self, wuge: dict, sancai: dict, bazi_match: dict | None) -> int:
        """计算综合评分。"""
        # 五格评分（各格吉凶）
        wuge_scores = []
        for key in ["tiange", "renge", "dige", "waige", "zonge"]:
            jx = wuge[key].get("jixiong", "半吉")
            score_map = {"吉": 90, "半吉": 60, "凶": 30}
            wuge_scores.append(score_map.get(jx, 50))

        # 人格、地格、总格权重更高
        wuge_score = (
            wuge_scores[0] * 0.1 +  # 天格
            wuge_scores[1] * 0.3 +  # 人格
            wuge_scores[2] * 0.25 + # 地格
            wuge_scores[3] * 0.1 +  # 外格
            wuge_scores[4] * 0.25   # 总格
        )

        # 三才评分
        sancai_score = sancai.get("score", 50)

        # 八字匹配评分
        bazi_score = bazi_match.get("score", 50) if bazi_match else 50

        # 综合（五格40% + 三才30% + 八字30%）
        total = wuge_score * 0.4 + sancai_score * 0.3 + bazi_score * 0.3
        return int(max(0, min(100, total)))

    def _generate_evaluation(
        self, total_score: int, wuge: dict, sancai: dict, bazi_match: dict | None
    ) -> dict:
        """生成综合评价。"""
        if total_score >= 85:
            level = "上佳"
            summary = "此姓名五格配置优良，三才流通，与命主八字相合，是难得的好名字"
        elif total_score >= 70:
            level = "良好"
            summary = "此姓名整体配置不错，五格三才较为和谐，对运势有正面助益"
        elif total_score >= 55:
            level = "中等"
            summary = "此姓名配置中等，有优点也有不足，可通过后天调整改善"
        elif total_score >= 40:
            level = "一般"
            summary = "此姓名配置欠佳，五格三才存在一些问题，建议考虑调整"
        else:
            level = "不佳"
            summary = "此姓名配置较差，五格三才多有冲克，建议重新取名"

        # 优点
        strengths = []
        for key, name in [("tiange", "天格"), ("renge", "人格"), ("dige", "地格"),
                          ("waige", "外格"), ("zonge", "总格")]:
            if wuge[key].get("jixiong") == "吉":
                strengths.append(f"{name}数理吉利")

        if sancai.get("jixiong") == "吉":
            strengths.append("三才配置良好")

        if bazi_match and bazi_match.get("score", 0) >= 70:
            strengths.append("与八字喜用神相合")

        # 不足
        weaknesses = []
        for key, name in [("tiange", "天格"), ("renge", "人格"), ("dige", "地格"),
                          ("waige", "外格"), ("zonge", "总格")]:
            if wuge[key].get("jixiong") == "凶":
                weaknesses.append(f"{name}数理不吉")

        if sancai.get("jixiong") == "凶":
            weaknesses.append("三才配置欠佳")

        if bazi_match and bazi_match.get("score", 0) < 50:
            weaknesses.append("与八字喜用神不合")

        return {
            "level": level,
            "summary": summary,
            "strengths": strengths if strengths else ["整体配置尚可"],
            "weaknesses": weaknesses if weaknesses else ["无明显不足"],
        }

    def _strokes_to_wuxing(self, strokes: int) -> str:
        """根据笔画数推断五行。"""
        # 1-2画属木，3-4画属火，5-6画属土，7-8画属金，9-0画属水
        last_digit = strokes % 10
        if last_digit in (1, 2):
            return "木"
        elif last_digit in (3, 4):
            return "火"
        elif last_digit in (5, 6):
            return "土"
        elif last_digit in (7, 8):
            return "金"
        else:  # 9, 0
            return "水"

    def _wuge_summary(self, wuge: dict) -> str:
        """五格简要总结。"""
        parts = []
        for key, name in [("tiange", "天"), ("renge", "人"), ("dige", "地"),
                          ("waige", "外"), ("zonge", "总")]:
            jx = wuge[key].get("jixiong", "?")
            num = wuge[key].get("number", 0)
            parts.append(f"{name}{num}({jx})")
        return " ".join(parts)
