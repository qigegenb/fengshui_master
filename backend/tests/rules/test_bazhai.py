"""八宅风水规则测试。

验证东西四命、命卦计算、游年星。
规则编号: BAZHAI-MG-001~010, BAZHAI-YN-001~010
"""

from fengshui.rules.bazhai import (
    calc_life_gua, life_gua_to_name, is_east_life,
    calc_life_gua_info, younian_star, get_younian_for_gua,
    check_house_life_match, house_gua_from_door,
    EAST_LIFE, WEST_LIFE, JI_XING, XIONG_XING,
)


class TestLifeGua:
    """命卦测试。"""

    def test_1990_male(self):
        """BAZHAI-MG-004: 1990男命=坎(1), 东四命。"""
        gua = calc_life_gua(1990, True)
        assert gua == 1  # 坎
        assert life_gua_to_name(gua) == "坎"
        assert is_east_life(gua) == True

    def test_1975_male(self):
        """BAZHAI-MG-004: 1975男命=兑(7), 西四命。"""
        gua = calc_life_gua(1975, True)
        assert gua == 7  # 兑
        assert is_east_life(gua) == False

    def test_2024_male(self):
        """BAZHAI-MG-005: 2024男命=震(3), 东四命。"""
        gua = calc_life_gua(2024, True)
        assert gua == 3  # 震
        assert is_east_life(gua) == True

    def test_gua_5_male(self):
        """BAZHAI-MG-006: 男命卦数5寄坤(2)。"""
        # 找一个卦数为5的年份+性别组合
        # 2000年男命: (99-00)%9 = 99%9 = 0 → 9 (离) 不是5
        # 1999年男命: (100-99)%9 = 1%9 = 1 → 坎
        # 1997年男命: (100-97)%9 = 3%9 = 3 → 震
        # 1995年男命: (100-95)%9 = 5%9 = 5 → 男寄坤
        gua = calc_life_gua(1995, True)
        assert gua == 2  # 男命5寄坤

    def test_gua_5_female(self):
        """BAZHAI-MG-006: 女命卦数5寄艮(8)。"""
        # 2000年女命: (00+6)%9 = 6%9 = 6 → 乾
        # 1999年女命: (99+5)%9 = 104%9 = 5 → 女寄艮
        gua = calc_life_gua(1999, False)
        assert gua == 8  # 女命5寄艮

    def test_life_gua_info(self):
        """BAZHAI-MG-001~010: 完整命卦信息。"""
        info = calc_life_gua_info(1990, True)
        assert info["gua_name"] == "坎"
        assert info["group"] == "东四命"
        assert "rules_applied" in info


class TestYouNian:
    """游年星测试。"""

    def test_younian_fuxing(self):
        """BAZHAI-YN-005: 伏位(本宫对自身)。"""
        assert younian_star("坎", "坎") == "伏位"
        assert younian_star("离", "离") == "伏位"

    def test_younian_yannian(self):
        """BAZHAI-YN-005: 延年(三爻全变)。"""
        # 坎↔离: 三爻全变 → 延年
        assert younian_star("坎", "离") == "延年"
        assert younian_star("离", "坎") == "延年"
        # 乾↔坤: 三爻全变 → 延年
        assert younian_star("乾", "坤") == "延年"

    def test_younian_shengqi(self):
        """BAZHAI-YN-005: 生气(仅下爻变)。"""
        # 坎(0,1,0) → 巽(0,1,1): 仅下爻变 → 生气
        assert younian_star("坎", "巽") == "生气"

    def test_younian_jueming(self):
        """BAZHAI-YN-005: 绝命(仅中爻变)。"""
        # 坎(0,1,0) → 震(1,0,0): 上爻和下爻变... 不对
        # 坎(0,1,0) → 坤(0,0,0): 仅中爻变 → 绝命
        assert younian_star("坎", "坤") == "绝命"

    def test_younian_table_symmetry(self):
        """BAZHAI-YN-007: 游年表完整性。"""
        from fengshui.rules.bazhai import YOUNIAN_TABLE, BAGUA
        # 8×8表完整
        for fg in BAGUA:
            for tg in BAGUA:
                star = YOUNIAN_TABLE[fg][tg]
                assert star in JI_XING + XIONG_XING

    def test_get_younian_for_gua(self):
        """BAZHAI-YN-004: 各宅吉凶方位。"""
        result = get_younian_for_gua("坎")
        assert len(result) == 8  # 八方
        # 坎宅应有四吉方四凶方
        ji = [d for d, s in result.items() if s in JI_XING]
        xiong = [d for d, s in result.items() if s in XIONG_XING]
        assert len(ji) == 4
        assert len(xiong) == 4


class TestHouseLifeMatch:
    """宅命相配测试。"""

    def test_house_gua_from_door(self):
        """BAZHAI-PM-002: 大门朝向定宅卦。"""
        assert house_gua_from_door("南") == "坎"  # 朝南→坐北→坎宅
        assert house_gua_from_door("北") == "离"  # 朝北→坐南→离宅
        assert house_gua_from_door("东") == "兑"  # 朝东→坐西→兑宅

    def test_match_east_east(self):
        """BAZHAI-PM-001~005: 东四命配东四宅=吉。"""
        # 1990男=坎(东四命), 门朝南→坎宅(东四宅) → 吉
        result = check_house_life_match(1, "南")
        assert result["compatibility"] == "吉"

    def test_match_east_west(self):
        """BAZHAI-PM-001~005: 东四命配西四宅=凶。"""
        # 1990男=坎(东四命), 门朝北→离宅(东四宅) → 吉
        # 门朝西→震宅(东四宅) → 吉
        # 门朝西北→巽宅(东四宅) → 吉
        # 门朝东南→乾宅(西四宅) → 凶
        result = check_house_life_match(1, "东南")
        assert result["compatibility"] == "凶"

    def test_match_west_west(self):
        """BAZHAI-PM-001~005: 西四命配西四宅=吉。"""
        # 1975男=兑(7,西四命), 门朝东南→乾宅(西四宅) → 吉
        result = check_house_life_match(7, "东南")
        assert result["compatibility"] == "吉"

    def test_auspicious_directions(self):
        """BAZHAI-PM-006: 四吉方四凶方。"""
        result = check_house_life_match(1, "南")
        assert len(result["auspicious_directions"]) == 4
        assert len(result["inauspicious_directions"]) == 4
