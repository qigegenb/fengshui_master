# 交互逻辑重构

## 竞品交互核心（参照图）

1. **空间映射**: 户型图上编号标注每个房间，红/绿色标识吉凶状态
2. **问题-方案-验证三段式**: 缺点列表（严重度）→ 化解方案（具体可执行动作）→ 优点确认
3. **Tabs 切换**: 优点 / 缺点 / 化解
4. **可操作性**: 化解措施是具体动作（"床头柜放一杯清水"），不是玄学术语

## 重构后的流程

```
首页
├── [免费] 八字排盘 → 表单 → 结果页（纯免费，无任何付费入口）
│     ├── ① 白话解读（日主性格 + 五行偏旺意味着什么 + 开运建议）
│     └── ② 专业排盘（四柱 + 五行条形图 + 十神 + 大运）
├── [¥29.9] 户型风水分析 → 上传 → 校正 → 分析页
│     ├── ① 总分 + 一句话
│     ├── ② 八宫图（3×3 网格，每宫标注吉凶颜色 + 房间名 + 游年星）
│     ├── ③ Tabs: 缺点 | 化解 | 优点
│     └── ④ 追问大师
└── 我的报告
```

## 后端改动

### 1. 报告接口增加 `floor_analysis` 字段（确定性计算，不依赖 LLM）
- 文件: `backend/src/fengshui/api/routes.py` + `models.py`
- ReportResponse 增加 `floor_analysis: Optional[dict]`
- 在 generate_report 中，当有 floor_plan_data 时，确定性计算:
```python
floor_analysis = {
  "palaces": [  # 8宫，每宫一条
    {"direction": "东北", "star": "五鬼", "auspicious": False,
     "rooms": ["儿童房"],
     "issues": [{"type": "五鬼位", "severity": "重", "impact": "...", "remedies": ["具体化解1", "具体化解2"]}],
    ...
  ],
  "highlights": [...],  # 优点列表（生气位房间等）
  "score": 62
}
```
- 化解方案来自静态知识映射（五鬼→放水/改床位/换房间，绝命→...，缺角→摆件补角）
- 新增 `backend/src/fengshui/rules/remedy.py`: 凶星化解知识库

### 2. LLM prompt 去除规则编号要求
- 文件: `backend/src/fengshui/agent/prompt.py`
- SYSTEM_PROMPT 中删除"必须严格引用规则编号"，改为"不要输出任何规则编号"
- 追问 fallback 文案删除"规则编号见报告rules_traced"

## 前端改动

### 3. 八字结果页重写（纯免费 + 白话解读）
- 文件: `frontend/src/pages/bazi-result/index.tsx` + `index.scss`
- 删除底部 CTA（"完整命理风水报告 ¥29.9"）
- 顶部新增白话解读卡:
  - 日主性格: day_master_element × strength 静态文案映射（10天干 × 旺/弱 = 性格描述）
  - 五行分析: 最旺/最弱 → 白话含义（"金气偏旺：性格果断刚毅，但容易固执"）
  - 开运建议: favorable_elements → 幸运色/方位/数字
- 专业排盘保留在下方（四柱盘 + 五行图 + 十神 + 大运）

### 4. WuxingRadar → CSS 条形图（修 SVG 崩溃）
- 文件: `frontend/src/components/WuxingRadar/index.tsx` + `index.scss`
- 纯 View + width% 横条，props 接口不变

### 5. ScoreRing → CSS 圆环（修 SVG 崩溃）
- 文件: `frontend/src/components/ScoreRing/index.tsx` + `index.scss`
- conic-gradient 进度环 + 居中分数 Text

### 6. 报告页重写为「户型分析页」
- 文件: `frontend/src/pages/report/index.tsx` + `index.scss`
- 布局（参照竞品）:
  - 顶部: ScoreRing(CSS版) + headline
  - 八宫图: 3×3 CSS Grid（中宫显示"宅命: 坎宅"），每格 = 方位 + 游年星 + 房间名 + 吉凶底色(绿/红/黄)
  - Tabs: 缺点 | 化解 | 优点
    - 缺点: 问题卡（房间名 + 凶星badge + 严重度条 + 影响描述）
    - 化解: 每个问题对应 2-3 条具体可执行措施（编号列表）
    - 优点: 吉位房间列表（⭐ 主卧·生气位 — 财运事业大吉）
  - LLM 叙述卡片折叠为"大师详解"区块（可选展开）
  - 底部: 追问输入 + 进入追问页
- 删除: 规则追溯区块、IssueCard rule 标签
- 数据来源: report API 的 `floor_analysis` 字段（确定性）+ cards（LLM 叙述）

### 7. 首页 + 户型上传页微调
- 首页: 八字卡"免费"标签保留，描述改白话；户型卡描述改为"逐房间吉凶分析+化解方案"
- floor-upload: 无八字时提示优化（"户型分析需要结合您的命理，请先填写出生信息（30秒）"）
- floor-correct → 提交后跳 report（不变）

### 8. 编译 + 端到端验证
- `npx taro build --type weapp`
- curl 验证 report API 返回 floor_analysis
- 确认 dist 无 svg 标签

## 实施顺序

1. 后端: remedy.py 化解知识库 → routes 增加 floor_analysis → prompt 去规则码 → 验证 API
2. 前端: WuxingRadar/ScoreRing 去 SVG → bazi-result 白话解读 → report 页重写 → 首页微调
3. 编译验证
