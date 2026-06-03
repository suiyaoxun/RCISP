// front_end_server/vue.config.js

const CopyWebpackPlugin = require('copy-webpack-plugin');
const xdhConfig = require('@xdh/my/core/vue.config');

// 提取原始配置中的 chainWebpack 函数
const originalChainWebpack = xdhConfig.chainWebpack;

module.exports = {
  ...xdhConfig,
  lintOnSave: false,
  chainWebpack: (chain) => {
    // 🔑 关键修复：在 @xdh/my 的 baseConfig 调用 .tap('copy') 之前，先注册插件
    if (!chain.plugins.has('copy')) {
      chain.plugin('copy').use(CopyWebpackPlugin, [[]]);
    }

    // 然后再执行 @xdh/my 原有的 chainWebpack 逻辑
    if (typeof originalChainWebpack === 'function') {
      originalChainWebpack(chain);
    }
  },
};