/**
 * 八字盘组件 - 四柱+日主展示
 */

import { View, Text } from "@tarojs/components";
import "./index.scss";

interface BaziPlateProps {
  fourPillars: {
    year: string;
    month: string;
    day: string;
    hour: string;
  };
  dayMaster?: string;
  nayin?: Record<string, string>;
}

export default function BaziPlate({ fourPillars, dayMaster, nayin }: BaziPlateProps) {
  const pillars = [
    { label: "年柱", ganzhi: fourPillars.year, nayin: nayin?.year },
    { label: "月柱", ganzhi: fourPillars.month, nayin: nayin?.month },
    { label: "日柱", ganzhi: fourPillars.day, nayin: nayin?.day, isDay: true },
    { label: "时柱", ganzhi: fourPillars.hour, nayin: nayin?.hour },
  ];

  return (
    <View className="bazi-plate">
      <View className="plate-row">
        {pillars.map((p) => (
          <View key={p.label} className={`plate-col ${p.isDay ? "day-col" : ""}`}>
            <Text className="col-label">{p.label}</Text>
            <Text className="col-gan">{p.ganzhi?.[0]}</Text>
            <Text className="col-zhi">{p.ganzhi?.[1]}</Text>
            {p.nayin && <Text className="col-nayin">{p.nayin}</Text>}
          </View>
        ))}
      </View>
      {dayMaster && (
        <View className="day-master-bar">
          <Text className="dm-label">日主</Text>
          <Text className="dm-value">{dayMaster}</Text>
        </View>
      )}
    </View>
  );
}
