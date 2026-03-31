import React, { useMemo } from 'react';
import ReactECharts from 'echarts-for-react';

export default function LiveChart({ dataPoints }) {

  const option = useMemo(() => {
    // If not enough data, just show basic structure
    const times = dataPoints.map(p => new Date(p.timestamp * 1000).toLocaleTimeString());
    const values = dataPoints.map(p => p.events_per_second);

    return {
      backgroundColor: 'transparent',
      tooltip: {
        trigger: 'axis',
        backgroundColor: 'rgba(17, 24, 39, 0.8)',
        borderColor: '#00f0ff',
        textStyle: { color: '#f1f5f9' }
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        top: '10%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: times,
        axisLine: { lineStyle: { color: '#334155' } },
        axisLabel: { color: '#94a3b8' }
      },
      yAxis: {
        type: 'value',
        splitLine: { lineStyle: { color: '#1e293b', type: 'dashed' } },
        axisLabel: { color: '#94a3b8' }
      },
      series: [
        {
          name: 'Events/sec',
          type: 'line',
          smooth: true,
          symbol: 'none',
          data: values,
          lineStyle: {
            color: '#00f0ff',
            width: 3
          },
          areaStyle: {
            color: {
              type: 'linear',
              x: 0, y: 0, x2: 0, y2: 1,
              colorStops: [
                { offset: 0, color: 'rgba(0, 240, 255, 0.5)' },
                { offset: 1, color: 'rgba(0, 240, 255, 0)' }
              ]
            }
          }
        }
      ]
    };
  }, [dataPoints]);

  return (
    <div className="glass-panel p-6 h-[400px]">
      <h3 className="text-slate-400 font-medium text-sm tracking-widest uppercase mb-4">Traffic Volume (Real-time)</h3>
      <ReactECharts 
        option={option} 
        style={{ height: '320px', width: '100%' }}
        opts={{ renderer: 'svg' }}
      />
    </div>
  );
}
