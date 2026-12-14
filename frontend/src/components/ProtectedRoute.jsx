import React from 'react'
import { Navigate } from 'react-router-dom'
import { AuthService } from '../services/api'

export const ProtectedRoute = ({ children }) => {
  if (!AuthService.isAuthenticated()) {
    return <Navigate to="/login" replace />
  }
  
  return children
}
