// babel.config.js - Taro 4 项目 Babel 配置
module.exports = {
  presets: [
    ["taro", {
      framework: "react",
      ts: true,
      compiler: "webpack5",
    }],
  ],
};
