import { defineConfig } from "@tarojs/cli";
import devConfig from "./dev";
import prodConfig from "./prod";

export default defineConfig(async (merge) => {
  // 按平台分离输出目录，避免多端构建产物互相覆盖：
  // weapp -> dist（对应 project.config.json 的 miniprogramRoot: "dist/"）
  // tt -> dist-tt、xhs -> dist-xhs、h5 -> dist-h5
  const platform = process.env.TARO_ENV || "weapp";
  const basedConfig = {
    projectName: "fengshui-frontend",
    date: "2024-1-1",
    designWidth: 750,
    deviceRatio: {
      640: 2.34 / 2,
      750: 1,
      375: 2,
      828: 2.34 / 2,
    },
    sourceRoot: "src",
    outputRoot: platform === "weapp" ? "dist" : `dist-${platform}`,
    plugins: ["@tarojs/plugin-platform-xhs"],
    defineConstants: {},
    copy: { patterns: [], options: {} },
    framework: "react",
    compiler: "webpack5",
    cache: { enable: false },
    mini: {
      postcss: {
        pxtransform: { enable: true, config: {} },
        cssModules: {
          enable: false,
          config: {
            namingPattern: "module",
            generateScopedName: "[name]__[local]___[hash:base64:5]",
          },
        },
      },
    },
    h5: {
      publicPath: "/",
      staticDirectory: "static",
      output: { filename: "js/[name].[hash:8].js", chunkFilename: "chunk/[name].[chunkhash:8].js" },
      miniCssExtractPluginOption: {
        ignoreOrder: true,
        filename: "css/[name].[hash].css",
        chunkFilename: "chunk/[name].[chunkhash].css",
      },
      postcss: {
        autoprefixer: { enable: true, config: {} },
        cssModules: {
          enable: false,
          config: {
            namingPattern: "module",
            generateScopedName: "[name]__[local]___[hash:base64:5]",
          },
        },
      },
    },
    rn: { appName: "taroDemo", postcss: { cssModules: { enable: false } } },
  };
  const env = process.env.NODE_ENV;
  return merge({}, basedConfig, env === "development" ? devConfig : prodConfig);
});
