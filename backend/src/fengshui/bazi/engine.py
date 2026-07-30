"""八字计算引擎顶层类。

输入出生信息 → 输出完整八字盘 JSON。
汇总所有八字子模块。
"""

from datetime import datetime
from typing import Optional

from .ganzhi import GAN_WUXING, get_nayin
from .wuxing import count_wuxing, day_master_strength
from .pillar import four_pillars
from .shishen import ten_gods_for_pillars, ten_god
from .dayun import calc_dayun, liu_nian


class BaZiEngine:
    """八字计算引擎。

    输入: 出生公历年月日时 + 性别 + 经度
    输出: 完整八字盘 JSON
    """

    def calculate(
        self,
        birth_time: str | datetime,
        is_male: bool = True,
        longitude: float = 116.4,
        early_late_zi: bool = True,
        use_true_solar_time: bool = True,
    ) -> dict:
        """计算八字盘。

        Args:
            birth_time: 出生时间 (str "1990-05-15 14:30" 或 datetime)
            is_male: 是否男命
            longitude: 经度 (默认北京116.4°)
            early_late_zi: 是否区分早晚子时
            use_true_solar_time: 是否使用真太阳时

        Returns: 完整八字盘
        """
        if isinstance(birth_time, str):
            dt = datetime.strptime(birth_time, "%Y-%m-%d %H:%M")
        else:
            dt = birth_time

        # 排四柱
        pillars = four_pillars(dt, longitude, early_late_zi, use_true_solar_time)

        # 日主
        day_gan = pillars["day_master"]
        day_xing = GAN_WUXING.get(day_gan, "")

        # 五行统计
        gz_list = [
            pillars["year_pillar"], pillars["month_pillar"],
            pillars["day_pillar"], pillars["hour_pillar"],
        ]
        wuxing_count = count_wuxing(gz_list)

        # 十神
        pillar_map = {
            "year": pillars["year_pillar"],
            "month": pillars["month_pillar"],
            "day": pillars["day_pillar"],
            "hour": pillars["hour_pillar"],
        }
        ten_gods = ten_gods_for_pillars(day_gan, pillar_map)

        # 日主旺衰
        strength = day_master_strength(day_gan, pillars["month_pillar"][1], gz_list)

        # 大运
        dayun = calc_dayun(
            dt, is_male, pillars["month_pillar"], pillars["year_pillar"][0], longitude,
        )

        # 流年
        current_year = datetime.now().year
        liunian = liu_nian(current_year, 10)

        # 纳音
        nayin = {k: get_nayin(v) for k, v in pillar_map.items()}

        # 喜用神 (简化版: 弱则喜生我/同类)
        favor = self._calc_favor(day_xing, strength)

        rules = pillars.get("rules_applied", [])
        rules.extend(["BAZHI-SS-001", "BAZHI-SS-002", "BAZHI-WX-001",
                       "BAZHI-WX-004", "BAZHI-WX-008", "BAZHI-DY-001",
                       "BAZHI-DY-002", "BAZHI-DY-004", "BAZHI-DY-007"])

        return {
            "solar_time": pillars["solar_time"],
            "true_solar_time": pillars["true_solar_time"],
            "four_pillars": {
                "year": pillars["year_pillar"],
                "month": pillars["month_pillar"],
                "day": pillars["day_pillar"],
                "hour": pillars["hour_pillar"],
            },
            "day_master": day_gan,
            "day_master_element": day_xing,
            "day_master_name": day_gan + day_xing,
            "strength": strength,
            "favorable_elements": favor,
            "wuxing_count": wuxing_count,
            "ten_gods": ten_gods,
            "nayin": nayin,
            "dayun": dayun,
            "liunian": liunian,
            "rules_applied": rules,
        }

    def _calc_favor(self, day_xing: str, strength: str) -> list[str]:
        """简化版喜用神：弱则喜生我/同类，旺则喜克我/我生/我克，中和喜通关。"""
        from .wuxing import SHENG, KE

        if not day_xing:
            return []

        if strength in ("偏弱",):
            # 喜同类（比劫）+ 生我（印）
            return [day_xing, SHENG.get(day_xing, "")]
        elif strength in ("偏旺",):
            # 喜克我（官杀）+ 我生（食伤）+ 我克（财）
            # KE 字典：key 克 value；因此克我者 = 满足 KE[e] == day_xing 的 e
            inverse_ke = next((k for k, v in KE.items() if v == day_xing), "")
            return [inverse_ke, SHENG.get(day_xing, ""), KE.get(day_xing, "")]
        else:
            # 中和：喜通关，用日主 + 生我
            return [day_xing, SHENG.get(day_xing, "")]
