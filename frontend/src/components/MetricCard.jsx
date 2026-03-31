import React from 'react';

export default function MetricCard({ title, value, unit, icon: Icon, trend, colorClass = "text-neon-cyan" }) {
  // Simple trend logic for demo
  const isPositive = trend >= 0;

  return (
    <div className="glass-panel p-6 relative overflow-hidden group hover:border-white/20 transition-all duration-300">
      <div className="flex justify-between items-start mb-4">
        <h3 className="text-slate-400 font-medium text-sm tracking-widest uppercase">{title}</h3>
        {Icon && (
          <div className={`p-2 rounded-lg bg-space-700/50 ${colorClass}`}>
            <Icon size={20} />
          </div>
        )}
      </div>
      
      <div className="flex items-baseline gap-2">
        <span className="text-4xl font-bold tracking-tight text-white">{value}</span>
        {unit && <span className="text-slate-400 text-sm font-medium">{unit}</span>}
      </div>

      {trend !== undefined && (
        <div className={`mt-4 text-xs flex items-center gap-1 font-medium ${isPositive ? 'text-neon-green' : 'text-neon-red'}`}>
          <span className="bg-current/10 px-2 py-0.5 rounded">
             {isPositive ? '+' : ''}{trend}%
          </span>
          <span className="text-slate-500 ml-1">vs last period</span>
        </div>
      )}
      
      {/* Decorative gradient blur in background */}
      <div className="absolute -bottom-6 -right-6 w-32 h-32 bg-current opacity-5 blur-3xl group-hover:opacity-10 transition-opacity"></div>
    </div>
  );
}
