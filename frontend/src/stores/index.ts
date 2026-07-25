/**
 * Zustand 状态管理
 * 全局存储: 用户输入信息 + 报告结果
 */

import { create } from "zustand";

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

export const useStore = create<AppState>((set) => ({
  birthTime: "",
  isMale: true,
  longitude: 116.4,
  baziResult: null,
  doorDirection: "南",
  floorPlanData: null,
  reportId: null,
  reportData: null,

  setBirthTime: (time) => set({ birthTime: time }),
  setIsMale: (isMale) => set({ isMale }),
  setLongitude: (lon) => set({ longitude: lon }),
  setBaziResult: (data) => set({ baziResult: data }),
  setDoorDirection: (dir) => set({ doorDirection: dir }),
  setFloorPlanData: (data) => set({ floorPlanData: data }),
  setReport: (id, data) => set({ reportId: id, reportData: data }),
  reset: () =>
    set({
      birthTime: "",
      isMale: true,
      longitude: 116.4,
      baziResult: null,
      doorDirection: "南",
      floorPlanData: null,
      reportId: null,
      reportData: null,
    }),
}));
