import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Layout } from './components/layout/Layout'
import { Dashboard } from './pages/Dashboard'
import { Signals } from './pages/Signals'
import { Battlecards } from './pages/Battlecards'
import { Competitors } from './pages/Competitors'
import { CompetitorDetail } from './pages/CompetitorDetail'
import { Landing } from './pages/Landing'
import { Ads } from './pages/Ads'
import { Login } from './pages/Login'
import { Register } from './pages/Register'
import { VerifyEmail } from './pages/VerifyEmail'
import { ForgotPassword } from './pages/ForgotPassword'
import { ResetPassword } from './pages/ResetPassword'
import { NotFound } from './pages/NotFound'
import { Settings } from './pages/Settings'
import { Chat } from './pages/Chat'
import { Analytics } from './pages/Analytics'
import { WinLoss } from './pages/WinLoss'
import { RfpAssistant } from './pages/RfpAssistant'
import { Predictions } from './pages/Predictions'
import { ProtectedRoute } from './components/ProtectedRoute'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/verify-email" element={<VerifyEmail />} />
        <Route path="/forgot-password" element={<ForgotPassword />} />
        <Route path="/reset-password" element={<ResetPassword />} />
        
        <Route element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/signals" element={<Signals />} />
          <Route path="/battlecards" element={<Battlecards />} />
          <Route path="/competitors" element={<Competitors />} />
          <Route path="/competitors/:id" element={<CompetitorDetail />} />
          <Route path="/ads" element={<Ads />} />
          <Route path="/settings" element={<Settings />} />
          <Route path="/chat" element={<Chat />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/win-loss" element={<WinLoss />} />
          <Route path="/rfp-assistant" element={<RfpAssistant />} />
          <Route path="/predictions" element={<Predictions />} />

        </Route>

        <Route path="*" element={<NotFound />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
