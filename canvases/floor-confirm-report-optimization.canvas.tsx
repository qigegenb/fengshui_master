import { Callout, Divider, Grid, H1, H2, Row, Stack, Stat, Table, Tag, Text } from 'qoder/canvas';

export default function FloorConfirmReportOptimization() {
  return (
    <Stack gap={20}>
      <H1>户型确认与报告优化 - 完成总结</H1>
      <Text tone="secondary">
        Spec 全部要求已实现并通过编译验证：户型校正页房间增删兜底 + 报告页"住宅匹配度"布局重排
      </Text>

      <Grid columns={4} gap={16}>
        <Stat value="6" label="修改文件" />
        <Stat value="2" label="核心功能" />
        <Stat value="8" label="报告区块重排" />
        <Stat value="1" label="构建验证通过" tone="success" />
      </Grid>

      <Divider />

      <H2>一、户型校正页：房间增删兜底</H2>
      <Table
        headers={['改动项', '说明', '文件']}
        rows={[
          ['识别失败仍跳校正页', '构建最小化 floorPlanData（空 rooms/默认 outline），统一跳转 floor-correct，不再直接跳报告页', 'floor-upload/index.tsx'],
          ['删除房间', '每个房间右侧红色"删除"按钮，Taro.showModal 确认后移除', 'floor-correct/index.tsx'],
          ['添加房间', '"+ 添加房间"虚线按钮 → 内联面板（Picker 选名称 + 方位）→ push {name, palace, polygon: []}', 'floor-correct/index.tsx'],
          ['空房间引导', 'rooms 为空时显示"未识别到房间，请手动添加您家的房间"', 'floor-correct/index.tsx'],
          ['补充"餐厅"', 'ROOM_FUNCTIONS 增加餐厅选项', 'floor-correct/index.tsx'],
          ['新增样式', '.room-delete / .add-room-btn / .add-room-panel / .empty-rooms-tip', 'floor-correct/index.scss'],
        ]}
      />

      <Divider />

      <H2>二、报告页优化</H2>
      <Callout tone="info" title="标题已改为「住宅匹配度」">
        navigationBarTitleText 更新于 report/index.config.ts
      </Callout>

      <Text weight="bold">新页面结构顺序（分数下方优先展示核心结论）：</Text>
      <Table
        headers={['顺序', '区块', '要点']}
        rows={[
          ['1', '顶部评分卡', 'ScoreRing + headline + 宅命概要（保留）'],
          ['2', '宅命相配分析', '绿/红大徽章 + 命卦↔宅卦对比 + 吉凶方位 chips + 白话提示语'],
          ['3', '当前户型关注点与化解参考', '左侧 4px 严重度色条卡片 + 影响描述 + 金色编号化解步骤；无问题时显示"格局方正"'],
          ['4', '户型九宫吉凶图', '原位置下移'],
          ['5', '吉位亮点', '原 highlights tab 独立为 section'],
          ['6', '大师详解', '折叠保留'],
          ['7', '追问', '保留'],
          ['8', '分析依据与免责声明', '页脚保留'],
        ]}
        rowTone={[undefined, 'success', 'warning', undefined, undefined, undefined, undefined, undefined]}
      />
      <Row gap={8}>
        <Tag tone="danger">已移除</Tag>
        <Text tone="secondary">原三 Tab（缺点/化解/优点）及相关 .tab-bar / .tabs-section / .issue-block / .remedy-block 样式已全部清理</Text>
      </Row>

      <Divider />

      <H2>三、验证结果</H2>
      <Callout tone="success" title="npm run build:weapp 编译通过">
        Compiled successfully in 2.37s — 无类型错误、无样式残留引用
      </Callout>

      <H2>涉及文件</H2>
      <Table
        headers={['文件路径', '改动类型']}
        rows={[
          ['frontend/src/pages/floor-upload/index.tsx', '识别失败兜底逻辑'],
          ['frontend/src/pages/floor-correct/index.tsx', '房间增删功能'],
          ['frontend/src/pages/floor-correct/index.scss', '增删样式'],
          ['frontend/src/pages/report/index.config.ts', '标题"住宅匹配度"'],
          ['frontend/src/pages/report/index.tsx', '布局重排 + 宅命相配卡 + 关注点化解卡'],
          ['frontend/src/pages/report/index.scss', '新增视觉样式 + 清理旧 Tab 样式'],
        ]}
      />

      <Text tone="secondary" size="small">Spec: 户型确认与报告优化_task-d26.md — 全部要求已逐项审计通过</Text>
    </Stack>
  );
}
