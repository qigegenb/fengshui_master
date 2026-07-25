/**
 * 识别结果校正页
 * 后端返回 outline+door+rooms，前端可拖拽门位置、点选各区域改功能标号
 * 提交走 /floor-plan/correct
 */

import { useState } from "react";
import { View, Text, Picker, Button } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { api } from "../../services/api";
import { useStore } from "../../stores";
import "./index.scss";

const DIRECTIONS = ["南", "北", "东", "西", "东南", "西南", "东北", "西北"];

const ROOM_FUNCTIONS = ["主卧", "次卧", "客厅", "厨房", "卫生间", "阳台", "书房", "储物"];

const SEVERITY_CLASS: Record<string, string> = {
  "轻": "sev-light",
  "中": "sev-medium",
  "重": "sev-heavy",
};

interface RecognizedRoom {
  name: string;
  palace: string;
  polygon: number[][];
}

export default function FloorCorrect() {
  const { floorPlanData, setFloorPlanData, doorDirection, setDoorDirection } = useStore();
  const [doorIdx, setDoorIdx] = useState(
    Math.max(0, DIRECTIONS.indexOf(doorDirection || "南"))
  );
  const [rooms, setRooms] = useState<RecognizedRoom[]>(
    floorPlanData
      ? (floorPlanData as { rooms?: RecognizedRoom[] }).rooms || []
      : []
  );
  const [submitting, setSubmitting] = useState(false);
  const [selectedRoomIdx, setSelectedRoomIdx] = useState<number>(-1);

  const onDoorChange = (e: { detail: { value: number | string } }) => {
    const idx = Number(e.detail.value);
    setDoorIdx(idx);
    setDoorDirection(DIRECTIONS[idx]);
  };

  const onRoomFunctionChange = (e: { detail: { value: number | string } }) => {
    if (selectedRoomIdx < 0) return;
    const funcIdx = Number(e.detail.value);
    const newRooms = [...rooms];
    newRooms[selectedRoomIdx] = {
      ...newRooms[selectedRoomIdx],
      name: ROOM_FUNCTIONS[funcIdx],
    };
    setRooms(newRooms);
  };

  const onSubmit = async () => {
    if (submitting) return;
    setSubmitting(true);
    const fpData = floorPlanData as Record<string, unknown>;
    const correctedData = {
      ...fpData,
      main_door: { ...(fpData.main_door as object || {}), direction: DIRECTIONS[doorIdx] },
      rooms,
      door_direction: DIRECTIONS[doorIdx],
      center: fpData.center || [0, 0],
      outline_polygon: fpData.outline_polygon || [[0, 0]],
    };

    try {
      // 提交校正走 /floor-plan/correct
      const result = await api.floorPlanCorrect(correctedData);
      setFloorPlanData(result);
      Taro.navigateTo({ url: "/pages/report/index" });
    } catch {
      // 校正失败也继续生成报告
      setFloorPlanData(correctedData);
      Taro.navigateTo({ url: "/pages/report/index" });
    } finally {
      setSubmitting(false);
    }
  };

  // 如果没有户型识别数据，显示提示
  if (!floorPlanData) {
    return (
      <View className="floor-correct">
        <View className="no-data">
          <Text className="no-data-icon">🏠</Text>
          <Text className="no-data-text">未检测到户型图数据</Text>
          <Text className="no-data-tip">请先上传户型图</Text>
          <Button
            className="go-upload-btn"
            onClick={() => Taro.navigateBack()}
          >
            返回上传
          </Button>
        </View>
      </View>
    );
  }

  const data = floorPlanData as {
    missing_corners?: Array<{ palace: string; severity: string }>;
    eight_palaces?: Record<string, unknown>;
  };

  return (
    <View className="floor-correct">
      <View className="correct-header">
        <Text className="correct-title">校正识别结果</Text>
        <Text className="correct-tip">请核对大门朝向和房间功能，可修改后提交</Text>
      </View>

      {/* 大门朝向校正 */}
      <View className="correct-section">
        <Text className="section-label">大门朝向</Text>
        <Picker mode="selector" range={DIRECTIONS} value={doorIdx} onChange={onDoorChange}>
          <View className="picker-value">
            <Text>{DIRECTIONS[doorIdx]}</Text>
            <Text className="picker-arrow">▼</Text>
          </View>
        </Picker>
      </View>

      {/* 缺角信息 */}
      {data.missing_corners && data.missing_corners.length > 0 && (
        <View className="correct-section">
          <Text className="section-label">检测到缺角</Text>
          <View className="missing-list">
            {data.missing_corners.map((mc, i) => (
              <View key={i} className={`missing-item ${SEVERITY_CLASS[mc.severity] || ""}`}>
                <Text className="missing-palace">{mc.palace}</Text>
                <Text className="missing-severity">{mc.severity}</Text>
              </View>
            ))}
          </View>
        </View>
      )}

      {/* 房间列表 - 点击修改功能 */}
      <View className="correct-section">
        <Text className="section-label">房间功能标注</Text>
        <View className="room-list">
          {rooms.map((room, i) => (
            <View
              key={i}
              className={`room-item ${selectedRoomIdx === i ? "selected" : ""}`}
              onClick={() => setSelectedRoomIdx(i)}
            >
              <View className="room-info">
                <Text className="room-name">{room.name}</Text>
                <Text className="room-palace">{room.palace}</Text>
              </View>
              {selectedRoomIdx === i && (
                <Picker
                  mode="selector"
                  range={ROOM_FUNCTIONS}
                  onChange={onRoomFunctionChange}
                >
                  <Text className="room-edit">修改 ▼</Text>
                </Picker>
              )}
            </View>
          ))}
        </View>
      </View>

      <View className="submit-btn" onClick={onSubmit}>
        <Text>{submitting ? "提交中..." : "确认提交，生成报告"}</Text>
      </View>
    </View>
  );
}
