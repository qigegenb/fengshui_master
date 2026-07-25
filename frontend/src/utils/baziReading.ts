/**
 * 八字白话解读文案生成
 * 将专业的日主/旺衰/喜用神转译成普通用户能看懂的话
 *
 * 设计目标：不同八字几乎必然产出不同解读，避免"结果雷同"。
 * - 性格底色按 10 天干细分（而非仅 5 五行）
 * - 旺衰说明嵌入日主五行
 * - 最强/最弱五行嵌入具体个数（个数随八字连续变化）
 */

// 日主天干 → 性格底色（10 天干各不相同，比仅按五行更精准）
const GAN_PERSONALITY: Record<string, string> = {
  甲: "如参天大树，正直仁厚、有担当，上进心强，天生自带领导力，不轻易向困难低头",
  乙: "如花草藤蔓，外柔内刚、适应力强，有耐心、能屈能伸，善于以柔克刚",
  丙: "如太阳当空，热情大方、光明磊落，充满正能量，走到哪里都能温暖身边的人",
  丁: "如灯烛之火，温柔细腻、洞察力强，外冷内热，善于照亮和照顾身边的人",
  戊: "如高山厚土，忠厚稳重、守信重诺，包容心强，是值得托付依靠的人",
  己: "如田园湿土，温和细致、善于包容，务实低调，擅长默默积累与滋养",
  庚: "如刀剑之金，果断刚毅、重情重义，执行力强，敢作敢当有魄力",
  辛: "如珠宝美玉，精致敏锐、自尊心强，气质优雅，追求品质与完美",
  壬: "如江河湖海，聪明机敏、胆识过人，适应力强，气势磅礴善谋略",
  癸: "如雨露甘霖，心思缜密、善解人意，温柔而有韧性，想象力丰富",
};

// 五行 → 性格底色（天干缺失时的兜底）
const ELEMENT_PERSONALITY: Record<string, string> = {
  金: "性格果断刚毅，重情重义，做事有原则、有魄力，天生自带气场",
  木: "心地仁慈宽厚，有上进心，像大树一样坚韧向上，富有同情心",
  水: "聪明机敏，适应力强，思维灵活善变通，洞察人心",
  火: "热情开朗，行动力强，待人彬彬有礼，充满感染力",
  土: "忠厚老实，稳重踏实，包容心强，是值得信赖的人",
};

// 旺衰 → 补充说明（{el} 替换为日主五行，使不同日主措辞不同）
const STRENGTH_NOTE: Record<string, string> = {
  旺: "{el}命日主自身能量充沛，主观意识强、有主见，但有时略显固执，宜多听取他人意见",
  弱: "{el}命日主性格温和内敛，善于配合协调，但有时决断力稍弱，宜多结交贵人助力",
  中和: "{el}命日主能量平衡，张弛有度，是比较理想的命局状态",
};

// 五行过旺的白话含义（个数由调用方嵌入）
const ELEMENT_EXCESS_DESC: Record<string, string> = {
  金: "讲义气、执行力强，但容易固执己见、锋芒太露",
  木: "上进心强、有主见，但容易钻牛角尖、不善变通",
  水: "聪明多智、心思细腻，但容易想太多、优柔寡断",
  火: "热情积极、雷厉风行，但容易急躁冲动、缺乏耐心",
  土: "稳重可靠、踏实肯干，但容易安于现状、缺乏变通",
};

// 五行不足的白话含义（个数由调用方嵌入）
const ELEMENT_DEFICIENT_DESC: Record<string, string> = {
  金: "决断力稍弱，可多接触白色、金属饰品来补益",
  木: "进取心稍弱，可多接触绿色、多亲近自然来补益",
  水: "灵活性稍弱，可多接触黑色蓝色、近水而居来补益",
  火: "行动力稍弱，可多接触红色、多晒太阳运动来补益",
  土: "稳定性稍弱，可多接触黄色、规律作息来补益",
};

// 喜用神 → 开运建议
export const ELEMENT_LUCK: Record<
  string,
  { color: string; direction: string; number: string; industry: string }
> = {
  金: { color: "白色、金色、银色", direction: "西方", number: "4、9", industry: "金融、五金、珠宝" },
  木: { color: "绿色、青色", direction: "东方", number: "3、8", industry: "教育、文化、园林" },
  水: { color: "黑色、蓝色", direction: "北方", number: "1、6", industry: "贸易、物流、水产" },
  火: { color: "红色、紫色", direction: "南方", number: "2、7", industry: "能源、餐饮、传媒" },
  土: { color: "黄色、棕色", direction: "中宫、西南", number: "5、0", industry: "地产、农业、建筑" },
};

export interface BaziReading {
  personality: string;
  strengthNote: string;
  strongest: { element: string; text: string };
  weakest: { element: string; text: string };
  favorable: string[];
}

/** 五行个数格式化：3.0 → "3"，3.2 → "3.2" */
function fmtCount(n: number): string {
  const r = Math.round(n * 10) / 10;
  return Number.isInteger(r) ? String(r) : r.toFixed(1);
}

/**
 * 生成白话解读
 * @param dayMaster 日主天干（如"庚"），用于 10 天干性格细分
 */
export function buildReading(
  dayMaster: string,
  dayMasterElement: string,
  strength: string,
  wuxingCount: Record<string, number>,
  favorableElements: string[]
): BaziReading {
  // 性格：优先 10 天干，兜底 5 五行
  const personality =
    GAN_PERSONALITY[dayMaster] ||
    ELEMENT_PERSONALITY[dayMasterElement] ||
    "性格独特，兼具多种特质";

  // 旺衰说明：嵌入日主五行
  let strengthKey = "中和";
  if (strength.includes("旺")) strengthKey = "旺";
  else if (strength.includes("弱")) strengthKey = "弱";
  const strengthNote = STRENGTH_NOTE[strengthKey].replace("{el}", dayMasterElement);

  // 最旺 / 最弱五行（嵌入具体个数，使不同八字解读几乎必然不同）
  const entries = Object.entries(wuxingCount || {});
  let strongest = { element: "", text: "" };
  let weakest = { element: "", text: "" };
  if (entries.length > 0) {
    const sorted = [...entries].sort((a, b) => b[1] - a[1]);
    const [maxEl, maxCount] = sorted[0];
    const [minEl, minCount] = sorted[sorted.length - 1];
    strongest = {
      element: maxEl,
      text: `五行中${maxEl}最旺（占${fmtCount(maxCount)}），${ELEMENT_EXCESS_DESC[maxEl] || ""}`,
    };
    weakest = {
      element: minEl,
      text: `五行中${minEl}最弱（占${fmtCount(minCount)}），${ELEMENT_DEFICIENT_DESC[minEl] || ""}`,
    };
  }

  // 喜用神去重
  const favorable = Array.from(new Set(favorableElements || [])).filter(Boolean);

  return { personality, strengthNote, strongest, weakest, favorable };
}
