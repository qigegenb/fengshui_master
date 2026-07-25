import {
  Callout,
  Divider,
  DocsSection,
  H1,
  H2,
  H3,
  MetricsGrid,
  Pill,
  Row,
  Stack,
  Table,
  Tag,
  Text,
  Timeline,
} from "qoder/canvas";

/**
 * 风水小程序「交互逻辑重构」目标完成总结报告。
 *
 * 核心成果：
 * 1. 拆分为两条独立产品线 —— 免费八字排盘（纯免费）+ 付费户型风水分析（¥29.9）
 * 2. 八字页增加白话解读，移除所有付费入口
 * 3. 户型页参照竞品实现「逐宫吉凶分析 + 可执行化解方案」三段式交互
 * 4. 修复微信小程序 SVG 崩溃问题（全部改为纯 CSS 实现）
 * 5. 移除所有规则编号（BAZHI-WX-001 类术语），面向普通用户说白话
 */

const backendChanges = [
  {
    file: "backend/src/fengshui/rules/remedy.py",
    change: "新增凶星/缺角/外煞化解知识库（具体可执行动作）",
    type: "新增",
  },
  {
    file: "backend/src/fengshui/api/analysis.py",
    change: "新增 build_floor_analysis 确定性逐宫吉凶计算（不依赖 LLM）",
    type: "新增",
  },
  {
    file: "backend/src/fengshui/api/routes.py",
    change: "report 集成 floor_analysis；bazi 补充 strength 等字段",
    type: "修改",
  },
  {
    file: "backend/src/fengshui/api/models.py",
    change: "ReportResponse 增加 floor_analysis；BaZiResponse 增加 3 字段",
    type: "修改",
  },
  {
    file: "backend/src/fengshui/agent/prompt.py",
    change: "删除「必须引用规则编号」要求，改为白话叙述",
    type: "修改",
  },
  {
    file: "backend/src/fengshui/agent/agent.py",
    change: "追问 fallback 文案删除规则码引用",
    type: "修改",
  },
];

const frontendChanges = [
  {
    file: "frontend/src/pages/report/index.tsx",
    change: "重写为户型分析页：八宫图 + 缺点/化解/优点 Tabs + 大师详解",
    type: "重写",
  },
  {
    file: "frontend/src/pages/bazi-result/index.tsx",
    change: "白话解读卡 + 移除付费 CTA + 专业排盘保留",
    type: "重写",
  },
  {
    file: "frontend/src/components/ScoreRing/index.tsx",
    change: "SVG 圆环 → conic-gradient 纯 CSS（修复崩溃）",
    type: "重写",
  },
  {
    file: "frontend/src/components/WuxingRadar/index.tsx",
    change: "SVG 雷达图 → CSS 横向条形图（修复崩溃）",
    type: "重写",
  },
  {
    file: "frontend/src/utils/baziReading.ts",
    change: "新增八字白话解读文案生成逻辑",
    type: "新增",
  },
  {
    file: "frontend/src/components/IssueCard/index.tsx",
    change: "删除 rule 标签（规则码合规）",
    type: "修改",
  },
];

const implementationSteps = [
  {
    id: "s1",
    timestamp: "Step 1",
    title: "后端：化解知识库 + floor_analysis",
    description:
      "创建 remedy.py（五鬼/绝命/六煞/祸害 + 缺角 + 外煞的具体化解动作），analysis.py 确定性计算逐宫吉凶，routes/models 接入。",
  },
  {
    id: "s2",
    timestamp: "Step 2",
    title: "后端：LLM prompt 去规则码",
    description: "SYSTEM_PROMPT 删除规则编号要求，追问 fallback 文案清理，面向普通用户输出白话。",
  },
  {
    id: "s3",
    timestamp: "Step 3",
    title: "前端：修复 SVG 崩溃",
    description: "ScoreRing / WuxingRadar 全部改为纯 CSS 实现，规避微信小程序 WXML 不支持 SVG 的限制。",
  },
  {
    id: "s4",
    timestamp: "Step 4",
    title: "前端：八字页白话解读 + 户型页重写",
    description: "八字页纯免费 + 白话解读卡；户型页参照竞品实现八宫图 + 三段式 Tabs + 大师详解折叠。",
  },
  {
    id: "s5",
    timestamp: "Step 5",
    title: "编译 + 端到端验证",
    description: "后端 60 个测试全过；report API 返回 floor_analysis；dist 无 SVG 残留、无规则码、无中文类名。",
  },
];

const verificationResults = [
  { item: "后端单元/集成测试", result: "60 个全部通过", status: "通过" },
  { item: "report API 返回 floor_analysis", result: "逐宫吉凶 + 化解方案 + 评分", status: "通过" },
  { item: "bazi API 返回新字段", result: "strength / favorable_elements / day_master_name", status: "通过" },
  { item: "dist 产物 SVG 残留", result: "0 个 svg 标签", status: "通过" },
  { item: "规则编号残留", result: "LLM cards 0 个规则码", status: "通过" },
  { item: "八字页付费 CTA", result: "已完全移除（纯免费）", status: "通过" },
];

const keyIssues = [
  {
    title: "Write 工具追加而非覆盖",
    detail: "重写 ScoreRing / WuxingRadar 时旧 SVG 内容被追加，导致重复声明编译错误。通过完整重写 + grep 验证清理。",
  },
  {
    title: "Pydantic response_model 字段过滤",
    detail: "八字引擎返回的 strength 等字段被 BaZiResponse 模型过滤。在 models.py 补充 Optional 字段后恢复。",
  },
  {
    title: "编译产物中文 Unicode 转义",
    detail: "webpack 将 JSX 中文转义为 \\uXXXX，grep 中文匹配为 0 属正常现象，运行时正确渲染。",
  },
];

export default function FengshuiInteractionRefactor() {
  return (
    <Stack gap={20}>
      <Stack gap={6}>
        <H1>风水小程序 · 交互逻辑重构总结</H1>
        <Text tone="secondary">
          目标：参照竞品交互，重构整体产品逻辑 —— 免费八字纯免费 + 付费户型分析逐宫吉凶化解。已全部完成并验证。
        </Text>
      </Stack>

      <MetricsGrid
        columns={4}
        items={[
          { label: "产品线", value: "2", description: "免费八字 / 付费户型", tone: "info" },
          { label: "后端测试", value: "60", valueSuffix: " 通过", tone: "success" },
          { label: "SVG 崩溃", value: "0", description: "全部改为纯 CSS", tone: "success" },
          { label: "规则码残留", value: "0", description: "面向用户说白话", tone: "success" },
        ]}
      />

      <Callout tone="success" title="核心成果">
        两条独立产品线落地：八字排盘「纯免费 + 白话解读」，户型分析「逐宫吉凶 + 可执行化解方案」。
        户型页完整复刻竞品三段式交互（缺点 → 化解 → 优点），化解措施为具体动作而非玄学术语。
      </Callout>

      <Divider />

      <Stack gap={12}>
        <H2>重构后的产品结构</H2>
        <Table
          columns={[
            { key: "line", title: "产品线", width: "22%" },
            { key: "price", title: "定价", width: "14%" },
            { key: "flow", title: "核心流程" },
          ]}
          rows={[
            {
              line: "八字排盘",
              price: "免费",
              flow: "表单 → 结果页（白话解读 + 专业排盘，无任何付费入口）",
            },
            {
              line: "户型风水分析",
              price: "¥29.9",
              flow: "上传 → 校正 → 分析页（总分 + 八宫图 + 缺点/化解/优点 Tabs + 追问大师）",
            },
          ]}
          rowKey="line"
        />
      </Stack>

      <Stack gap={12}>
        <H2>后端改动</H2>
        <Table
          columns={[
            { key: "file", title: "文件", width: "38%" },
            { key: "change", title: "改动" },
            {
              key: "type",
              title: "类型",
              width: "10%",
              render: (row) => <Pill tone={row.type === "新增" ? "success" : "info"}>{row.type}</Pill>,
            },
          ]}
          rows={backendChanges}
          rowKey="file"
        />
      </Stack>

      <Stack gap={12}>
        <H2>前端改动</H2>
        <Table
          columns={[
            { key: "file", title: "文件", width: "38%" },
            { key: "change", title: "改动" },
            {
              key: "type",
              title: "类型",
              width: "10%",
              render: (row) => (
                <Pill tone={row.type === "新增" ? "success" : row.type === "重写" ? "warning" : "info"}>
                  {row.type}
                </Pill>
              ),
            },
          ]}
          rows={frontendChanges}
          rowKey="file"
        />
      </Stack>

      <Divider />

      <Stack gap={12}>
        <H2>实施过程</H2>
        <Timeline events={implementationSteps} />
      </Stack>

      <Stack gap={12}>
        <H2>验证结果</H2>
        <Table
          columns={[
            { key: "item", title: "验证项", width: "34%" },
            { key: "result", title: "结果" },
            {
              key: "status",
              title: "状态",
              width: "10%",
              render: (row) => <Tag tone="success">{row.status}</Tag>,
            },
          ]}
          rows={verificationResults}
          rowKey="item"
        />
      </Stack>

      <Divider />

      <DocsSection title="关键问题与修复">
        <Stack gap={10}>
          {keyIssues.map((issue) => (
            <Stack key={issue.title} gap={2}>
              <Row gap={8} align="center">
                <H3>{issue.title}</H3>
              </Row>
              <Text tone="secondary" size="small">
                {issue.detail}
              </Text>
            </Stack>
          ))}
        </Stack>
      </DocsSection>

      <Text tone="tertiary" size="small">
        后端运行于 localhost:8000（已加载新代码）；前端最新编译产物位于 frontend/dist/。
      </Text>
    </Stack>
  );
}
