/**
 * Zustand 状态管理
 * 全局存储: 用户输入信息 + 报告结果
 * 关键字段经 Taro storage 持久化，小程序切后台/重进不丢数据
 */

import Taro from "@tarojs/taro";
import { create } from "zustand";
import { persist, createJSONStorage, StateStorage } from "zustand/middleware";

/** Taro storage 适配器（同步 API 包装为 zustand persist 的 StateStorage） */
const taroStorage: StateStorage = {
  getItem: (name) => {
    const v = Taro.getStorageSync(name);
    return v === "" || v === undefined ? null : v;
  },
  setItem: (name, value) => {
    Taro.setStorageSync(name, value);
  },
  removeItem: (name) => {
    Taro.removeStorageSync(name);
  },
};

interface AppState {
  // 八字表单数据
  birthTime: string;
  isMale: boolean;
  longitude: number;

  // 八字结果（页面间传递）
  baziResult: unknown | null;

  // 户型数据
  doorDirection: string;
  floorPlanData: unknown | null;

  // 报告数据
  reportId: string | null;
  reportData: unknown | null;

  // 设置器
  setBirthTime: (time: string) => void;
  setIsMale: (isMale: boolean) => void;
  setLongitude: (lon: number) => void;
  setBaziResult: (data: unknown | null) => void;
  setDoorDirection: (dir: string) => void;
  setFloorPlanData: (data: unknown | null) => void;
  setReport: (id: string, data: unknown) => void;
  reset: () => void;
}

const initialState = {
  birthTime: "",
  isMale: true,
  longitude: 116.4,
  baziResult: null,
  doorDirection: "南",
  floorPlanData: null,
  reportId: null,
  reportData: null,
};

export const useStore = create<AppState>()(
  persist(
    (set) => ({
      ...initialState,

      setBirthTime: (time) => set({ birthTime: time }),
      setIsMale: (isMale) => set({ isMale }),
      setLongitude: (lon) => set({ longitude: lon }),
      setBaziResult: (data) => set({ baziResult: data }),
      setDoorDirection: (dir) => set({ doorDirection: dir }),
      setFloorPlanData: (data) => set({ floorPlanData: data }),
      setReport: (id, data) => set({ reportId: id, reportData: data }),
      reset: () => set(initialState),
    }),
    {
      name: "fs-app-store",
      storage: createJSONStorage(() => taroStorage),
      // floorPlanData 为多边形坐标大数据，不持久化（storage 上限 10MB，且可重新上传）
      partialize: (state) => ({
        birthTime: state.birthTime,
        isMale: state.isMale,
        longitude: state.longitude,
        doorDirection: state.doorDirection,
        baziResult: state.baziResult,
        reportId: state.reportId,
        reportData: state.reportData,
      }),
    }
  )
);
