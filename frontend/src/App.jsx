import { useState, useEffect } from 'react'
import { Activity, Zap, Users, DollarSign, SignalHigh, AlertTriangle, Monitor, Smartphone, AlertOctagon, TrendingUp } from 'lucide-react'
import { useWebSocket } from './hooks/useWebSocket'
import MetricCard from './components/MetricCard'
import LiveChart from './components/LiveChart'
import DataIngester from './components/DataIngester'

// We point to localhost API directly, assuming standard local execution
const WS_URL = 'ws://localhost:8000/api/stream/ws';

function App() {
  const { data: liveMetrics, isConnected } = useWebSocket(WS_URL);
  const [history, setHistory] = useState([]);

  useEffect(() => {
    if (liveMetrics) {
      setHistory(prev => {
        const newHistory = [...prev, liveMetrics];
        if (newHistory.length > 30) newHistory.shift();
        return newHistory;
      });
    }
  }, [liveMetrics]);

  // Default empty states mapped from our new advanced processor
  const eps = liveMetrics?.events_per_second || 0;
  const rev = liveMetrics?.revenue_last_minute || 0;
  const total5m = liveMetrics?.total_events_5m || 0;
  const alerts = liveMetrics?.alerts || [];
  
  // New Business Metrics mappings
  const aov = liveMetrics?.aov_1m || 0;
  const errorRate = liveMetrics?.error_rate_5m || 0;
  const desktop = liveMetrics?.desktop_users || 0;
  const mobile = liveMetrics?.mobile_users || 0;

  return (
    <div className="min-h-screen p-6 md:p-12 relative overflow-hidden">
      {/* Background gradients */}
      <div className="fixed top-[-20%] left-[-10%] w-[50%] h-[50%] bg-neon-violet/20 rounded-full blur-[120px] pointer-events-none"></div>
      <div className="fixed bottom-[-20%] right-[-10%] w-[50%] h-[50%] bg-neon-cyan/20 rounded-full blur-[120px] pointer-events-none"></div>

      <div className="max-w-7xl mx-auto relative z-10">
        
        {/* Header */}
        <header className="flex flex-col md:flex-row justify-between items-start md:items-center mb-10 gap-4">
          <div>
            <h1 className="text-4xl md:text-5xl font-black text-gradient tracking-tight mb-2">
              PulseIQ Mission Control
            </h1>
            <p className="text-slate-400">Real-Time Executive Analytics Engine</p>
          </div>
          
          <div className="flex items-center gap-4">
            <div className="glass-panel px-4 py-2 flex items-center gap-3 rounded-full">
              <span className="text-sm font-medium text-slate-300">Engine Core</span>
              <div className="flex items-center gap-2">
                <div className={`w-2.5 h-2.5 rounded-full ${isConnected ? 'bg-neon-green animate-pulse-slow' : 'bg-neon-red'}`}></div>
                <span className={`text-xs font-bold uppercase ${isConnected ? 'text-neon-green' : 'text-neon-red'}`}>
                  {isConnected ? 'LIVE' : 'DISCONNECTED'}
                </span>
              </div>
            </div>
          </div>
        </header>

        {/* Dense 2x4 KPIs Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <MetricCard title="Velocity (EPS)" value={eps} icon={Zap} colorClass="text-neon-cyan" />
          <MetricCard title="Revenue (1m)" value={`$${rev.toLocaleString()}`} icon={DollarSign} colorClass="text-neon-green" />
          <MetricCard title="Volume (5m)" value={total5m.toLocaleString()} icon={Activity} colorClass="text-neon-violet" />
          <MetricCard title="Active Users" value={Math.floor(total5m * 0.4)} icon={Users} colorClass="text-pink-400" />
          
          <MetricCard title="AOV (1m)" value={`$${aov.toLocaleString()}`} icon={TrendingUp} colorClass="text-yellow-400" />
          <MetricCard title="Error Rate" value={`${errorRate}%`} icon={AlertOctagon} colorClass="text-neon-red" />
          <MetricCard title="Desktop Share" value={desktop} icon={Monitor} colorClass="text-blue-400" />
          <MetricCard title="Mobile Share" value={mobile} icon={Smartphone} colorClass="text-orange-400" />
        </div>

        {/* Charts Section */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <LiveChart dataPoints={history} />
          </div>
          
          <div className="flex flex-col gap-6">
            <div className="glass-panel p-6 flex flex-col flex-1">
              <h3 className="text-slate-400 font-medium text-sm tracking-widest uppercase mb-6 flex items-center gap-2">
                <SignalHigh size={18} /> Intelligent Insights
              </h3>
              
              <div className="flex-1 flex flex-col gap-4 overflow-y-auto pr-2">
                {alerts.length > 0 ? (
                  alerts.map((alert, idx) => (
                    <div key={idx} className="p-4 rounded-xl bg-red-900/30 border border-red-500/50 relative overflow-hidden group">
                      <div className="absolute top-0 right-0 w-16 h-16 bg-red-500/10 blur-xl group-hover:bg-red-500/20 transition-all"></div>
                      <span className="text-red-400 text-xs font-bold uppercase tracking-wider mb-2 flex items-center gap-1">
                        <AlertTriangle size={14} /> Anomaly Detected
                      </span>
                      <p className="text-sm text-slate-200 font-medium">{alert.name}</p>
                      <p className="text-xs text-slate-400 mt-1">Rule: {alert.metric} {alert.operator} {alert.threshold} (Current: {typeof alert.value === 'number' ? alert.value.toFixed(2) : alert.value})</p>
                    </div>
                  ))
                ) : (
                  <div className="p-4 rounded-xl bg-space-700/50 border border-white/5 flex flex-col items-center justify-center h-full text-center">
                    <Activity size={32} className="text-space-700 mb-3" />
                    <span className="text-slate-400 text-sm font-medium">System acting normal.</span>
                    <p className="text-xs text-slate-500 mt-1">No anomalies detected in rolling windows.</p>
                  </div>
                )}
              </div>
            </div>

            {/* Document Ingestion Component */}
            <div className="h-64">
              <DataIngester />
            </div>
          </div>
          
        </div>

      </div>
    </div>
  )
}

export default App
