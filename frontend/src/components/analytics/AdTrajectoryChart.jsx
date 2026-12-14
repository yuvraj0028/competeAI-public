import React from 'react'
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'

export const AdTrajectoryChart = ({ data }) => {
  if (!data || data.length === 0) {
    return <div className="analytics-empty">No ad data for this period</div>
  }
  return (
    <ResponsiveContainer width="100%" height={280}>
      <AreaChart data={data} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
        <XAxis
          dataKey="month"
          tick={{ fontSize: 11, fill: 'rgba(255,255,255,0.4)' }}
          tickFormatter={(val) => {
            const d = new Date(val)
            return d.toLocaleDateString('en-US', { month: 'short', year: '2-digit' })
          }}
        />
        <YAxis tick={{ fontSize: 11, fill: 'rgba(255,255,255,0.4)' }} />
        <Tooltip
          labelFormatter={(val) => {
            const d = new Date(val)
            return d.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })
          }}
          contentStyle={{
            background: '#14141f',
            border: '1px solid rgba(255,255,255,0.1)',
            borderRadius: 8,
            color: '#fff',
            fontSize: 12,
          }}
        />
        <Area
          type="monotone"
          dataKey="ad_count"
          stroke="#f59e0b"
          fill="#f59e0b"
          fillOpacity={0.15}
          strokeWidth={2}
        />
      </AreaChart>
    </ResponsiveContainer>
  )
}
