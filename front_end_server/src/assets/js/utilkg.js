export const options1 = {
  title: {
    text: ''
  },
  tooltip: {},
  toolbox: {
    show: true,
    feature: {
      restore: {
        show: true
      },
      saveAsImage: {
        show: true
      }
    }
  },
  animationDurationUpdate: 1500,
  animationEasingUpdate: 'quinticInOut',
  label: {
    normal: {
      show: true,
      textStyle: {
        fontSize: 12
      }
    }
  },
  legend: {
    show: true,
    data: ['Country', 'Province', 'City', 'District', 'Street', 'Region', 'Statistics', 'Proxy'],
    textStyle: {
      color: '#000'
    },
    icon: 'circle',
    type: 'scroll',
    orient: 'vertical',
    left: 'auto',
    top: 'auto',
    bottom: 'auto',
    itemWidth: 10,
    itemHeight: 10
  },
  series: [
    {
      type: 'graph',
      layout: 'force',
      symbolSize: 45,
      focusNodeAdjacency: true, // 是否在鼠标移到节点上的时候突出显示节点以及节点的边和邻接节点。
      roam: true, // 是否开启鼠标缩放和平移漫游
      draggable: true, // 是否可拖拽
      label: {
        show: true,
        fontSize: 12
      },
      force: {
        repulsion: 400,
        friction: 0.2
      },
      edgeSymbol: ['circle', 'arrow'], // 设置边两端的形状
      edgeSymbolSize: [1, 10],
      edgeLabel: {
        normal: {
          show: true,
          textStyle: {
            fontSize: 10
          },
          formatter: '{c}'
        }
      },
      lineStyle: {
        normal: {
          opacity: 0.9,
          width: 1,
          curveness: 0
        }
      },
      categories: [
        {
          name: 'Country'
        },
        {
          name: 'Province'
        },
        {
          name: 'City'
        },
        {
          name: 'District'
        },
        {
          name: 'Street'
        },
        {
          name: 'Region'
        },
        {
          name: 'Statistics'
        },
        {
          name: 'Proxy'
        }
      ],
      data: null,
      links: null
    }
  ]
};

export const options2 = {
  title: {
    text: ''
  },
  tooltip: {
    formatter: function(x) {
      return x.data.des;
  }
  },
  toolbox: {
    show: true,
    feature: {
      restore: {
        show: true
      },
      saveAsImage: {
        show: true
      }
    }
  },
  animationDurationUpdate: 1500,
  animationEasingUpdate: 'quinticInOut',
  label: {
    normal: {
      show: true,
      textStyle: {
        fontSize: 12
      }
    }
  },
  legend: {
    show: true,
    data: ['Country', 'Province', 'City', 'District', 'Street', 'Region', 'Statistics', 'Proxy'],
    textStyle: {
      color: '#000'
    },
    icon: 'circle',
    type: 'scroll',
    orient: 'vertical',
    left: 'auto',
    top: 'auto',
    bottom: 'auto',
    itemWidth: 10,
    itemHeight: 10
  },
  series: [
    {
      type: 'graph',
      layout: 'force',
      symbolSize: 45,
      focusNodeAdjacency: false, // 是否在鼠标移到节点上的时候突出显示节点以及节点的边和邻接节点。
      roam: true, // 是否开启鼠标缩放和平移漫游
      draggable: true, // 是否可拖拽
      label: {
        show: true,
        fontSize: 12
      },
      force: {
        repulsion: 400,
        friction: 0.2
      },
      edgeSymbol: ['circle', 'arrow'], // 设置边两端的形状
      edgeSymbolSize: [1, 10],
      edgeLabel: {
        normal: {
          show: true,
          textStyle: {
            fontSize: 10
          },
          formatter: '{c}'
        }
      },
      lineStyle: {
        normal: {
          opacity: 0.9,
          width: 1,
          curveness: 0
        }
      },
      categories: [
        {
          name: 'Country'
        },
        {
          name: 'Province'
        },
        {
          name: 'City'
        },
        {
          name: 'District'
        },
        {
          name: 'Street'
        },
        {
          name: 'Region'
        },
        {
          name: 'Statistics'
        },
        {
          name: 'Proxy'
        }
      ],
      data: null,
      links: null
    }
  ]
};

export const options3 = {
  backgroundColor: '#160d09',
  title: {
    text: '红色文化知识管理图谱',
    left: 'center',
    top: 10,
    textStyle: {
      color: '#f8d18a',
      fontSize: 18,
      fontWeight: 'bold'
    }
  },
  tooltip: {
    trigger: 'item',
    formatter: function(x) {
      if (x.dataType === 'node') {
        return `<div style="color:#fff"><strong>${x.data.name}</strong><br/>类型: ${x.data.value || '未知'}<br/>ID: ${x.data.id || ''}</div>`
      }
      return `<div style="color:#fff"><strong>关系</strong>: ${x.data.name || x.data.value || ''}</div>`
    }
  },
  toolbox: {
    show: true,
    feature: {
      restore: {
        show: true
      },
      saveAsImage: {
        show: true
      }
    },
    left: '5%'
  },
  animationDurationUpdate: 1500,
  animationEasingUpdate: 'quinticInOut',
  label: {
    show: true,
    fontSize: 12,
    color: '#f5e8c2'
  },
  legend: {
    show: true,
    data: ['Country', 'Province', 'City', 'District', 'Street', 'Region', 'Statistics', 'Proxy', '幼儿园', '小学', '中学', '中专', '大专院校', '驾校', '党校', 'State', 'FreeState'],
    textStyle: {
      color: '#f5e8c2'
    },
    icon: 'circle',
    type: 'scroll',
    orient: 'vertical',
    left: '5%',
    top: '15%',
    bottom: '15%',
    itemWidth: 12,
    itemHeight: 12
  },
  color: ['#c62828', '#d84315', '#f4511e', '#ff8f00', '#ffb74d', '#ffd54f', '#8d6e63', '#4e342e', '#26c6da', '#78909c'],
  series: [
    {
      type: 'graph',
      layout: 'force',
      symbolSize: 50,
      focusNodeAdjacency: true,
      roam: true,
      draggable: true,
      label: {
        show: true,
        fontSize: 12,
        color: '#f5e8c2'
      },
      force: {
        repulsion: 900,
        edgeLength: [130, 240],
        gravity: 0.18,
        layoutAnimation: true
      },
      edgeSymbol: ['circle', 'arrow'],
      edgeSymbolSize: [2, 10],
      edgeLabel: {
        show: true,
        fontSize: 10,
        color: '#fdeac3',
        formatter: '{c}'
      },
      lineStyle: {
        opacity: 0.86,
        width: 1.4,
        curveness: 0.2,
        color: '#f6b68d'
      },
      itemStyle: {
        borderColor: '#fff',
        borderWidth: 1,
        shadowBlur: 16,
        shadowColor: 'rgba(255, 138, 101, 0.45)'
      },
      categories: [
        { name: 'Country', itemStyle: { color: '#d32f2f' } },
        { name: 'Province', itemStyle: { color: '#e64a19' } },
        { name: 'City', itemStyle: { color: '#ff8f00' } },
        { name: 'District', itemStyle: { color: '#fdd835' } },
        { name: 'Street', itemStyle: { color: '#8d6e63' } },
        { name: 'Region', itemStyle: { color: '#4e342e' } },
        { name: 'Statistics', itemStyle: { color: '#29b6f6' } },
        { name: 'Proxy', itemStyle: { color: '#7e57c2' } },
        { name: '幼儿园', itemStyle: { color: '#c62828' } },
        { name: '小学', itemStyle: { color: '#f4511e' } },
        { name: '中学', itemStyle: { color: '#ff8f00' } },
        { name: '中专', itemStyle: { color: '#ffb74d' } },
        { name: '大专院校', itemStyle: { color: '#ffd54f' } },
        { name: '驾校', itemStyle: { color: '#8d6e63' } },
        { name: '党校', itemStyle: { color: '#d84315' } },
        { name: 'State', itemStyle: { color: '#29b6f6' } },
        { name: 'FreeState', itemStyle: { color: '#78909c' } }
      ],
      data: [],
      links: []
    }
  ]
};

export const qaoptions = {
  title: {
    text: ''
  },
  tooltip: {
    formatter: function(x) {
      return x.data.des;
  }
  },
  animationDurationUpdate: 1500,
  animationEasingUpdate: 'quinticInOut',
  label: {
    normal: {
      show: true,
      textStyle: {
        fontSize: 12
      }
    }
  },
  legend: {
    show: true,
    data: ['Country', 'Province', 'City', 'District', 'Street', 'Region', 'Statistics', 'Proxy', '幼儿园', '小学', '中学', '中专', '大专院校', '驾校', '党校', 'State', 'FreeState'],
    textStyle: {
      color: '#000'
    },
    icon: 'circle',
    type: 'scroll',
    orient: 'horizontal',
    left: 'auto',
    top: 'auto',
    bottom: 'auto',
    itemWidth: 10,
    itemHeight: 10
  },
  series: [
    {
      type: 'graph',
      layout: 'force',
      symbolSize: 45,
      focusNodeAdjacency: false, // 是否在鼠标移到节点上的时候突出显示节点以及节点的边和邻接节点。
      roam: true, // 是否开启鼠标缩放和平移漫游
      draggable: true, // 是否可拖拽
      label: {
        show: true,
        fontSize: 12
      },
      force: {
        repulsion: 400,
        friction: 0.2
      },
      edgeSymbol: ['circle', 'arrow'], // 设置边两端的形状
      edgeSymbolSize: [1, 10],
      edgeLabel: {
        normal: {
          show: true,
          textStyle: {
            fontSize: 10
          },
          formatter: '{c}'
        }
      },
      lineStyle: {
        normal: {
          opacity: 0.9,
          width: 1,
          curveness: 0
        }
      },
      categories: [
        {
          name: 'Country'
        },
        {
          name: 'Province'
        },
        {
          name: 'City'
        },
        {
          name: 'District'
        },
        {
          name: 'Street'
        },
        {
          name: 'Region'
        },
        {
          name: 'Statistics'
        },
        {
          name: 'Proxy'
        },
        {
          name: '幼儿园'
        },
        {
          name: '小学'
        },
        {
          name: '中学'
        },
        {
          name: '中专'
        },
        {
          name: '大专院校'
        },
        {
          name: '驾校'
        },
        {
          name: '党校'
        },
        {
          name: 'State'
        },
        {
          name: 'FreeState'
        }
      ],
      data: [],
      links: []
    }
  ]
};

export const optionsProduct1 = {
  title: {
    text: ''
  },
  tooltip: {
    formatter: function(x) {
      return x.data.des;
  }
  },
  animationDurationUpdate: 1500,
  animationEasingUpdate: 'quinticInOut',
  label: {
    normal: {
      show: true,
      textStyle: {
        fontSize: 12
      }
    }
  },
  legend: {
    show: true,
    data: ['Product', 'Attribute'],
    textStyle: {
      color: '#000'
    },
    icon: 'circle',
    type: 'scroll',
    orient: 'vertical',
    left: 'auto',
    top: 'auto',
    bottom: 'auto',
    itemWidth: 10,
    itemHeight: 10
  },
  series: [
    {
      type: 'graph',
      layout: 'force',
      symbolSize: 45,
      focusNodeAdjacency: false, // 是否在鼠标移到节点上的时候突出显示节点以及节点的边和邻接节点。
      roam: true, // 是否开启鼠标缩放和平移漫游
      draggable: true, // 是否可拖拽
      label: {
        show: true,
        fontSize: 12
      },
      force: {
        repulsion: 400,
        friction: 0.2
      },
      edgeSymbol: ['circle', 'arrow'], // 设置边两端的形状
      edgeSymbolSize: [1, 10],
      edgeLabel: {
        normal: {
          show: true,
          textStyle: {
            fontSize: 10
          },
          formatter: '{c}'
        }
      },
      lineStyle: {
        normal: {
          opacity: 0.9,
          width: 1,
          curveness: 0
        }
      },
      categories: [
        {
          name: 'Product'
        },
        {
          name: 'Attribute'
        }
      ],
      data: [],
      links: []
    }
  ]
};

export const optionsProduct2 = {
  title: {
    text: ''
  },
  tooltip: {
    formatter: function(x) {
      return x.data.des;
  }
  },
  animationDurationUpdate: 1500,
  animationEasingUpdate: 'quinticInOut',
  label: {
    normal: {
      show: true,
      textStyle: {
        fontSize: 12
      }
    }
  },
  legend: {
    show: true,
    data: ['Product', 'RecommendationProduct'],
    textStyle: {
      color: '#000'
    },
    icon: 'circle',
    type: 'scroll',
    orient: 'vertical',
    left: 'auto',
    top: 'auto',
    bottom: 'auto',
    itemWidth: 10,
    itemHeight: 10
  },
  series: [
    {
      type: 'graph',
      layout: 'force',
      symbolSize: 45,
      focusNodeAdjacency: false, // 是否在鼠标移到节点上的时候突出显示节点以及节点的边和邻接节点。
      roam: true, // 是否开启鼠标缩放和平移漫游
      draggable: true, // 是否可拖拽
      label: {
        show: true,
        fontSize: 12
      },
      force: {
        repulsion: 400,
        friction: 0.2
      },
      edgeSymbol: ['circle', 'arrow'], // 设置边两端的形状
      edgeSymbolSize: [1, 10],
      edgeLabel: {
        normal: {
          show: true,
          textStyle: {
            fontSize: 10
          },
          formatter: '{c}'
        }
      },
      lineStyle: {
        normal: {
          opacity: 0.9,
          width: 1,
          curveness: 0
        }
      },
      categories: [
        {
          name: 'Product'
        },
        {
          name: 'RecommendationProduct'
        }
      ],
      data: [],
      links: []
    }
  ]
};

export const kgoptions2 = {
  title: {
    text: ''
  },
  tooltip: {},
  animationDurationUpdate: 1500,
  animationEasingUpdate: 'quinticInOut',
  label: {
    normal: {
      show: true,
      textStyle: {
        fontSize: 12
      }
    }
  },
  legend: {
    show: true,
    data: ['Country', 'Province', 'City', 'District', 'Street', 'Region', 'Statistics', 'Proxy'],
    textStyle: {
      color: '#000'
    },
    icon: 'circle',
    type: 'scroll',
    orient: 'vertical',
    left: 'auto',
    top: 'auto',
    bottom: 'auto',
    itemWidth: 10,
    itemHeight: 10
  },
  series: [
    {
      type: 'graph',
      layout: 'force',
      symbolSize: 45,
      focusNodeAdjacency: true, // 是否在鼠标移到节点上的时候突出显示节点以及节点的边和邻接节点。
      roam: true, // 是否开启鼠标缩放和平移漫游
      draggable: true, // 是否可拖拽
      label: {
        show: true,
        fontSize: 12
      },
      force: {
        repulsion: 400,
        friction: 0.2
      },
      edgeSymbolSize: [4, 50],
      edgeLabel: {
        normal: {
          show: true,
          textStyle: {
            fontSize: 10
          },
          formatter: '{c}'
        }
      },
      lineStyle: {
        normal: {
          opacity: 0.9,
          width: 1,
          curveness: 0
        }
      },
      categories: [
        {
          name: 'Country'
        },
        {
          name: 'Province'
        },
        {
          name: 'City'
        },
        {
          name: 'District'
        },
        {
          name: 'Street'
        },
        {
          name: 'Region'
        },
        {
          name: 'Statistics'
        },
        {
          name: 'Proxy'
        }
      ],
      data: [
        {
          name: '徐贱云'
        },
        {
          name: '冯可梁',
          category: 0
        },
        {
          name: '邓志荣',
          category: 0
        },
        {
          name: '李荣庆',
          category: 0
        },
        {
          name: '郑志勇',
          category: 1
        },
        {
          name: '赵英杰',
          category: 1
        },
        {
          name: '王承军',
          category: 1
        },
        {
          name: '陈卫东',
          category: 1
        },
        {
          name: '邹劲松',
          category: 2
        },
        {
          name: '赵成',
          category: 2
        },
        {
          name: '陈现忠',
          category: 2
        },
        {
          name: '陶泳',
          category: 2
        },
        {
          name: '王德福',
          category: 2
        }
      ],
      links: [
        {
          source: 0,
          target: 1,
          value: '夫妻'
        },
        {
          source: 0,
          target: 2,
          value: '子女'
        },
        {
          source: 0,
          target: 3,
          value: '夫妻'
        },
        {
          source: 0,
          target: 4,
          value: '父母'
        },
        {
          source: 1,
          target: 2,
          value: '表亲'
        },
        {
          source: 0,
          target: 5,
          value: '朋友'
        },
        {
          source: 4,
          target: 5,
          value: '朋友'
        },
        {
          source: 2,
          target: 8,
          value: '叔叔'
        },
        {
          source: 0,
          target: 12,
          value: '朋友'
        },
        {
          source: 6,
          target: 11,
          value: '爱人'
        },
        {
          source: 6,
          target: 3,
          value: '朋友'
        },
        {
          source: 7,
          target: 5,
          value: '朋友'
        },
        {
          source: 9,
          target: 10,
          value: '朋友'
        },
        {
          source: 3,
          target: 10,
          value: '朋友'
        },
        {
          source: 2,
          target: 11,
          value: '同学'
        }
      ]
    }
  ]
};

export const optionsKgCompute = {
  title: {
    text: ''
  },
  tooltip: {
    formatter: function(x) {
      return x.data.des;
  }
  },
  toolbox: {
    show: true,
    feature: {
      restore: {
        show: true
      },
      saveAsImage: {
        show: true
      }
    }
  },
  animationDurationUpdate: 1500,
  animationEasingUpdate: 'quinticInOut',
  label: {
    normal: {
      show: true,
      textStyle: {
        fontSize: 12
      }
    }
  },
  legend: {
    show: true,
    data: ['Country', 'Province', 'City', 'District'],
    textStyle: {
      color: '#000'
    },
    icon: 'circle',
    type: 'scroll',
    orient: 'vertical',
    left: 'auto',
    top: 'auto',
    bottom: 'auto',
    itemWidth: 10,
    itemHeight: 10
  },
  series: [
    {
      type: 'graph',
      layout: 'force',
      symbolSize: 45,
      focusNodeAdjacency: false, // 是否在鼠标移到节点上的时候突出显示节点以及节点的边和邻接节点。
      roam: true, // 是否开启鼠标缩放和平移漫游
      draggable: true, // 是否可拖拽
      label: {
        show: true,
        fontSize: 12
      },
      force: {
        repulsion: 400,
        friction: 0.2
      },
      edgeSymbol: ['circle', 'arrow'], // 设置边两端的形状
      edgeSymbolSize: [1, 10],
      edgeLabel: {
        normal: {
          show: true,
          textStyle: {
            fontSize: 10
          },
          formatter: '{c}'
        }
      },
      lineStyle: {
        normal: {
          opacity: 0.9,
          width: 1,
          curveness: 0
        }
      },
      categories: [
        {
          name: 'Country'
        },
        {
          name: 'Province'
        },
        {
          name: 'City'
        },
        {
          name: 'District'
        }
      ],
      data: null,
      links: null
    }
  ]
};

export const optionsErrorKg = {
  title: {
    text: ''
  },
  tooltip: {
    formatter: function(x) {
      return x.data.des;
  }
  },
  toolbox: {
    show: true,
    feature: {
      restore: {
        show: true
      },
      saveAsImage: {
        show: true
      }
    }
  },
  animationDurationUpdate: 1500,
  animationEasingUpdate: 'quinticInOut',
  label: {
    normal: {
      show: true,
      textStyle: {
        fontSize: 12
      }
    }
  },
  legend: {
    show: true,
    data: ['Country', 'Province', 'City', 'District', 'Street', 'Region', 'Statistics', 'Proxy'],
    textStyle: {
      color: '#000'
    },
    icon: 'circle',
    type: 'scroll',
    orient: 'vertical',
    left: 'auto',
    top: 'auto',
    bottom: 'auto',
    itemWidth: 10,
    itemHeight: 10
  },
  series: [
    {
      type: 'graph',
      layout: 'force',
      symbolSize: 45,
      focusNodeAdjacency: false, // 是否在鼠标移到节点上的时候突出显示节点以及节点的边和邻接节点。
      roam: true, // 是否开启鼠标缩放和平移漫游
      draggable: true, // 是否可拖拽
      label: {
        show: true,
        fontSize: 12
      },
      force: {
        repulsion: 1000,
        friction: 0.2,
        gravity: 0.1
      },
      edgeSymbol: ['circle', 'arrow'], // 设置边两端的形状
      edgeSymbolSize: [1, 10],
      edgeLabel: {
        normal: {
          show: true,
          textStyle: {
            fontSize: 10
          },
          formatter: '{c}'
        }
      },
      lineStyle: {
        normal: {
          opacity: 0.9,
          width: 1,
          curveness: 0
        }
      },
      categories: [
        {
          name: 'Country'
        },
        {
          name: 'Province'
        },
        {
          name: 'City'
        },
        {
          name: 'District'
        },
        {
          name: 'Street'
        },
        {
          name: 'Region'
        },
        {
          name: 'Statistics'
        },
        {
          name: 'Proxy'
        }
      ],
      data: null,
      links: null
    }
  ]
};