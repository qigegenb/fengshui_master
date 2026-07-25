/// <reference types="@tarojs/taro" />

declare module "*.png";
declare module "*.jpg";
declare module "*.jpeg";
declare module "*.gif";

declare const definePageConfig: (config: Record<string, unknown>) => Record<string, unknown>;
declare const definePagesConfig: (config: Record<string, unknown>) => Record<string, unknown>;
declare const defineAppConfig: (config: Record<string, unknown>) => Record<string, unknown>;
