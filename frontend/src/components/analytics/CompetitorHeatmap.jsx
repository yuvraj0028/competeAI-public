import React from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'

export const CompetitorHeatmap = ({ data }) => {
  if (!data || data.length === 0) {
    return <div className="analytics-empty">No competitor activity for this period</div>
  }
  return (
    <ResponsiveContainer width="100%" height={240}>
      <BarChart data={data} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
        <XAxis dataKey="competitor_name" tick={{ fontSize: 11, fill: 'rgba(255,255,255,0.4)' }} />
        <YAxis tick={{ fontSize: 11, fill: 'rgba(255,255,255,0.4)' }} />
        <Tooltip
          cursor={false}
          contentStyle={{
            background: '#14141f',
            border: '1px solid rgba(255,255,255,0.1)',
            borderRadius: 8,
            color: '#fff',
            fontSize: 12,
          }}
        />
        <Bar dataKey="activity_count" fill="#06b6d4" radius={[4, 4, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  )
}
