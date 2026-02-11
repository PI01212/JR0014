// 小程序端ECharts配置
// 由于小程序环境限制，需要使用适配版本的ECharts

// 这里使用简化版本的ECharts配置
// 实际项目中应该从官方下载适配小程序的ECharts版本

// 导出基本的echarts对象，避免在小程序端报错
const echarts = {
  init: function(canvas, theme, options) {
    // 模拟ECharts实例
    const chart = {
      setOption: function(option) {
        console.log('Setting chart option:', option);
        // 在实际环境中，这里应该调用真实的ECharts方法
      },
      resize: function() {
        console.log('Resizing chart');
      },
      dispatchAction: function(action) {
        console.log('Dispatching action:', action);
      },
      dispose: function() {
        console.log('Disposing chart');
      }
    };
    return chart;
  }
};

export default echarts;
export * from 'echarts';
