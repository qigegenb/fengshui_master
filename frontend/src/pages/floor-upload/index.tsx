/**
 * 户型图上传页（户型风水分析 · 独立链路）
 * 拍照/相册上传户型图 + 同页填写生辰八字（不跳转八字排盘功能）
 * 户型分析需结合命理计算命卦，故出生日期/时辰/性别与图片在同一页采集
 * 上传后调用 /floor-plan 识别，跳转校正页
 */

import { useState } from "react";
import { View, Text, Picker } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { api } from "../../services/api";
import { useStore } from "../../stores";
import "./index.scss";

const DIRECTIONS = ["南", "北", "东", "西", "东南", "西南", "东北", "西北"];
const HOURS = [
  "子(23-1)", "丑(1-3)", "寅(3-5)", "卯(5-7)", "辰(7-9)", "巳(9-11)",
  "午(11-13)", "未(13-15)", "申(15-17)", "酉(17-19)", "戌(19-21)", "亥(21-23)",
];
const HOUR_VALUES = [0, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21];

export default function FloorUpload() {
  const { doorDirection, setDoorDirection, setFloorPlanData, setBirthTime, setIsMale } = useStore();
  const [dirIdx, setDirIdx] = useState(
    Math.max(0, DIRECTIONS.indexOf(doorDirection || "南"))
  );
  const [imagePath, setImagePath] = useState("");
  const [date, setDate] = useState("1990-05-15");
  const [hourIdx, setHourIdx] = useState(7); // 未时
  const [male, setMale] = useState(true);
  const [loading, setLoading] = useState(false);

  const onChooseImage = () => {
    Taro.chooseImage({
      count: 1,
      sizeType: ["compressed"],
      sourceType: ["album", "camera"],
      success: (res) => {
        const tempPath = res.tempFilePaths?.[0] || res.tempFiles?.[0]?.path;
        if (!tempPath) {
          Taro.showToast({ title: "选择图片失败，请重试", icon: "none" });
          return;
        }

        // 微信临时文件在开发者工具/部分机型下 uploadFile 会报 file not found，
        // 先把临时文件保存到本地用户目录，再用保存后的路径上传
        try {
          // 优先使用微信原生 fs，Taro 封装在部分版本不稳定
          const fs = wx.getFileSystemManager();
          const userPath = wx.env.USER_DATA_PATH;
          const savedPath = `${userPath}/floor_plan_${Date.now()}.jpg`;
          fs.saveFile({
            tempFilePath: tempPath,
            filePath: savedPath,
            success: () => setImagePath(savedPath),
            fail: (err: any) => {
              console.error("saveFile fail:", err);
              setImagePath(tempPath);
            },
          });
        } catch (err) {
          console.error("getFileSystemManager error:", err);
          setImagePath(tempPath);
        }
      },
      fail: (err: any) => {
        console.error("chooseImage fail:", err);
        Taro.showToast({ title: "选择图片失败", icon: "none" });
      },
    });
  };

  const onDirChange = (e: { detail: { value: number | string } }) => {
    const idx = Number(e.detail.value);
    setDirIdx(idx);
    setDoorDirection(DIRECTIONS[idx]);
  };

  const onRecognize = async () => {
    if (loading) return;
    if (!imagePath) {
      Taro.showToast({ title: "请先选择户型图", icon: "none" });
      return;
    }

    // 本页直接采集生辰八字并写入 store（报告接口内部据此计算命卦，无需跳转八字排盘）
    const hour = HOUR_VALUES[hourIdx];
    const birthTime = `${date} ${String(hour).padStart(2, "0")}:00`;
    setBirthTime(birthTime);
    setIsMale(male);
    setDoorDirection(DIRECTIONS[dirIdx]);

    setLoading(true);
    try {
      const result = await api.floorPlan(imagePath, DIRECTIONS[dirIdx]);
      setFloorPlanData(result);
      Taro.navigateTo({ url: "/pages/floor-correct/index" });
    } catch {
      // 识别失败 → 仍进入校正页，用户可手动录入房间（兜底）
      Taro.showToast({ title: "识别失败，请手动补充房间信息", icon: "none" });
      setFloorPlanData({
        outline_polygon: [[0, 0]],
        center: [0, 0],
        main_door: { position: [0, 0], direction: DIRECTIONS[dirIdx] },
        eight_palaces: {},
        missing_corners: [],
        rooms: [],
      });
      setTimeout(() => {
        Taro.navigateTo({ url: "/pages/floor-correct/index" });
      }, 1500);
    } finally {
      setLoading(false);
    }
  };

  return (
    <View className="floor-upload">
      <View className="upload-area" onClick={onChooseImage}>
        {imagePath ? (
          <Text className="uploaded-text">已选择图片，点击重新选择</Text>
        ) : (
          <>
            <Text className="upload-icon">+</Text>
            <Text className="upload-text">拍照/选择户型图</Text>
            <Text className="upload-tip">请拍正，包含整张户型图</Text>
          </>
        )}
      </View>

      {/* 生辰八字：户型分析需结合命理计算命卦，本页直接填写 */}
      <View className="form-section">
        <Text className="form-label">出生日期</Text>
        <Picker mode="date" value={date} onChange={(e) => setDate(e.detail.value)}>
          <View className="picker-value">
            <Text>{date}</Text>
            <Text className="picker-arrow">▼</Text>
          </View>
        </Picker>
      </View>

      <View className="form-section">
        <Text className="form-label">出生时辰</Text>
        <Picker
          mode="selector"
          range={HOURS}
          value={hourIdx}
          onChange={(e) => setHourIdx(Number(e.detail.value))}
        >
          <View className="picker-value">
            <Text>{HOURS[hourIdx]}</Text>
            <Text className="picker-arrow">▼</Text>
          </View>
        </Picker>
      </View>

      <View className="form-section">
        <Text className="form-label">性别</Text>
        <View className="gender-switch">
          <View
            className={`gender-btn ${male ? "active" : ""}`}
            onClick={() => setMale(true)}
          >
            <Text>男</Text>
          </View>
          <View
            className={`gender-btn ${!male ? "active" : ""}`}
            onClick={() => setMale(false)}
          >
            <Text>女</Text>
          </View>
        </View>
      </View>

      <View className="form-section">
        <Text className="form-label">大门朝向</Text>
        <Picker mode="selector" range={DIRECTIONS} value={dirIdx} onChange={onDirChange}>
          <View className="picker-value">
            <Text>{DIRECTIONS[dirIdx]}</Text>
            <Text className="picker-arrow">▼</Text>
          </View>
        </Picker>
      </View>

      <View className="submit-btn" onClick={onRecognize}>
        <Text>{loading ? "识别中..." : "上传识别"}</Text>
      </View>
    </View>
  );
}
