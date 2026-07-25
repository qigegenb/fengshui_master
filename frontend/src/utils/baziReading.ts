/**
 * 八字白话解读文案生成
 * 将专业的日主/旺衰/喜用神转译成普通用户能看懂的话
 */

// 日主五行 → 性格底色
const ELEMENT_PERSONALITY: Record<string, string> = {
  金: "性格果断刚毅，重情重义，做事有原则、有魄力，天生自带气场",
  木: "心地仁慈宽厚，有上进心，像大树一样坚韧向上，富有同情心",
  水: "聪明机敏，适应力强，思维灵活善变通，洞察人心",
  火: "热情开朗，行动力强，待人彬彬有礼，充满感染力",
  土: "忠厚老实，稳重踏实，包容心强，是值得信赖的人",
};

// 旺衰 → 补充说明
const STRENGTH_NOTE: Record<string, string> = {
  旺: "自身能量充沛，主观意识强，但有时略显固执，宜多听取他人意见",
  弱: "性格温和内敛，善于配合，但有时决断力稍弱，宜多结交贵人助力",
  中和: "能量平衡，张弛有度，是比较理想的命局状态",
};

// 五行过旺/过弱的白话含义
const ELEMENT_EXCESS: Record<string, string> = {
  金: "金气偏旺：讲义气、执行力强，但容易固执己见、锋芒太露",
  木: "木气偏旺：上进心强、有主见，但容易钻牛角尖、不善变通",
  水: "水气偏旺：聪明多智、心思细腻，但容易想太多、优柔寡断",
  火: "火气偏旺：热情积极、雷厉风行，但容易急躁冲动、缺乏耐心",
  土: "土气偏旺：稳重可靠、踏实肯干，但容易安于现状、缺乏变通",
};

const ELEMENT_DEFICIENT: Record<string, string> = {
  金: "金气不足：决断力稍弱，可多接触白色、金属饰品来补益",
  木: "木气不足：进取心稍弱，可多接触绿色、多亲近自然来补益",
  水: "水气不足：灵活性稍弱，可多接触黑色蓝色、近水而居来补益",
  火: "火气不足：行动力稍弱，可多接触红色、多晒太阳运动来补益",
  土: "土气不足：稳定性稍弱，可多接触黄色、规律作息来补益",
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

/**
 * 生成白话解读
 */
export function buildReading(
  dayMasterElement: string,
  strength: string,
  wuxingCount: Record<string, number>,
  favorableElements: string[]
): BaziReading {
  const personality = ELEMENT_PERSONALITY[dayMasterElement] || "性格独特，兼具多种特质";

  let strengthKey = "中和";
  if (strength.includes("旺")) strengthKey = "旺";
  else if (strength.includes("弱")) strengthKey = "弱";
  const strengthNote = STRENGTH_NOTE[strengthKey];

  // 最旺 / 最弱五行
  const entries = Object.entries(wuxingCount || {});
  let strongest = { element: "", text: "" };
  let weakest = { element: "", text: "" };
  if (entries.length > 0) {
    const sorted = [...entries].sort((a, b) => b[1] - a[1]);
    const [maxEl] = sorted[0];
    const [minEl] = sorted[sorted.length - 1];
    strongest = { element: maxEl, text: ELEMENT_EXCESS[maxEl] || "" };
    weakest = { element: minEl, text: ELEMENT_DEFICIENT[minEl] || "" };
  }

  // 喜用神去重
  const favorable = Array.from(new Set(favorableElements || [])).filter(Boolean);

  return { personality, strengthNote, strongest, weakest, favorable };
}
