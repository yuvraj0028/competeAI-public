import React from 'react';
import { Navigate } from 'react-router-dom';

/**
 * ResetPassword is no longer needed with the OTP flow.
 * The entire reset process now happens on the ForgotPassword page.
 * This component redirects legacy links to the new flow.
 */
export const ResetPassword = () => {
  return <Navigate to="/forgot-password" replace />;
};
