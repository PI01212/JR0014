import * as echarts from './echarts';

const ctx = wx.createCanvasContext('bloodSugarChart');

function getChart(canvas, width, height) {
  const chart = echarts.init(canvas, null, {
    width: width,
    height: height,
    renderer: 'canvas'
  });
  canvas.setChart = function(chart) {
    this.__chart = chart;
  };
  canvas.getChart = function() {
    return this.__chart;
  };
  canvas.addEventListener = function() {};
  canvas.removeEventListener = function() {};
  return chart;
}

Component({
  properties: {
    canvasId: {
      type: String,
      value: 'ec-canvas'
    },
    ec: {
      type: Object,
      value: {}
    }
  },
  data: {
    isUseNewCanvas: true
  },
  ready: function() {
    if (!this.data.ec || !this.data.ec.onInit) {
      console.warn('组件需绑定 ec 变量，例：<ec-canvas id="mychart-dom-line" canvas-id="mychart-line" ec="{{ ec }}"></ec-canvas>');
      return;
    }
    if (!echarts) {
      console.warn('没有引入 echarts');
      return;
    }
    const query = wx.createSelectorQuery().in(this);
    query.select('.ec-canvas').boundingClientRect(res => {
      if (!res) {
        console.error('未找到 canvas 节点');
        return;
      }
      const width = res.width;
      const height = res.height;
      const canvasQuery = wx.createSelectorQuery().in(this);
      canvasQuery.select(`#${this.data.canvasId}`).node().exec((canvasNode) => {
        if (!canvasNode || !canvasNode[0] || !canvasNode[0].node) {
          console.error('获取 canvas 节点失败');
          return;
        }
        const chart = getChart(canvasNode[0].node, width, height);
        this.chart = chart;
        this.data.ec.onInit(chart);
      });
    }).exec();
  },
  methods: {
    getChart: function() {
      return this.chart;
    },
    touchStart: function(e) {
      if (this.chart) {
        this.chart.dispatchAction({
          type: 'takeGlobalCursor',
          key: 'toolbox',
          dataIndex: e.touches[0].datasetIndex
        });
      }
    },
    touchMove: function(e) {
      if (this.chart) {
        const touch = e.touches[0];
        this.chart.dispatchAction({
          type: 'pan',
          start: [touch.x, touch.y],
          end: [touch.x - e.deltaX, touch.y - e.deltaY]
        });
      }
    },
    touchEnd: function(e) {
      if (this.chart) {
        this.chart.dispatchAction({
          type: 'takeGlobalCursor',
          key: 'dataZoomSelect',
          dataIndex: e.changedTouches[0].datasetIndex
        });
      }
    }
  }
});
