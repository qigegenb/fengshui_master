/**
 * 户型图上传页
 * 拍照/相册，提示拍正、包含整张图
 * 上传后调用 /floor-plan 识别，跳转校正页
 */

import { useState } from "react";
import { View, Text, Picker } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { api } from "../../services/api";
import { useStore } from "../../stores";
import "./index.scss";

const DIRECTIONS = ["南", "北", "东", "西", "东南", "西南", "东北", "西北"];

export default function FloorUpload() {
  const { doorDirection, setDoorDirection, setFloorPlanData, birthTime } = useStore();
  const [dirIdx, setDirIdx] = useState(
    Math.max(0, DIRECTIONS.indexOf(doorDirection || "南"))
  );
  const [imagePath, setImagePath] = useState("");
  const [loading, setLoading] = useState(false);

  const onChooseImage = () => {
    Taro.chooseImage({
      count: 1,
      sizeType: ["compressed"],
      sourceType: ["album", "camera"],
      success: (res) => {
        setImagePath(res.tempFilePaths[0]);
      },
    });
  };

  const onDirChange = (e: { detail: { value: number | string } }) => {
    const idx = Number(e.detail.value);
    setDirIdx(idx);
    setDoorDirection(DIRECTIONS[idx]);
  };

  const onRecognize = async () => {
    if (!birthTime) {
      Taro.showToast({ title: "户型分析需结合命理，请先填写出生信息（30秒）", icon: "none" });
      Taro.navigateTo({ url: "/pages/bazi-form/index" });
      return;
    }
    if (!imagePath) {
      Taro.showToast({ title: "请先选择户型图", icon: "none" });
      return;
    }

    setLoading(true);
    setDoorDirection(DIRECTIONS[dirIdx]);

    try {
      const result = await api.floorPlan(imagePath, DIRECTIONS[dirIdx]);
      setFloorPlanData(result);
      Taro.navigateTo({ url: "/pages/floor-correct/index" });
    } catch {
      // 识别失败，跳过校正直接生成报告
      Taro.showToast({ title: "识别失败，将跳过户型校正", icon: "none" });
      setTimeout(() => {
        Taro.navigateTo({ url: "/pages/report/index" });
      }, 1500);
    } finally {
      setLoading(false);
    }
  };

  const onSkip = () => {
    if (!birthTime) {
      Taro.showToast({ title: "户型分析需结合命理，请先填写出生信息（30秒）", icon: "none" });
      Taro.navigateTo({ url: "/pages/bazi-form/index" });
      return;
    }
    setDoorDirection(DIRECTIONS[dirIdx]);
    Taro.navigateTo({ url: "/pages/report/index" });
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

      <View className="skip-btn" onClick={onSkip}>
        <Text>跳过户型，仅看八字报告</Text>
      </View>
    </View>
  );
}
