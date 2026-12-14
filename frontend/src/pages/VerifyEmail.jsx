import React, { useState, useEffect } from 'react';
import { useNavigate, Link, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Mail, ShieldCheck, Loader2 } from 'lucide-react';
import { AuthService } from '../services/api';
import { Button } from '../components/common/Button';

export const VerifyEmail = () => {
  const [email, setEmail] = useState('');
  const [otp, setOtp] = useState('');
  const [status, setStatus] = useState('idle'); // idle, verifying, success, error
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [countdown, setCountdown] = useState(0);
  const navigate = useNavigate();
  const location = useLocation();

  React.useEffect(() => {
    if (location.state?.email) {
      setEmail(location.state.email);
    }
  }, [location]);

  const [resending, setResending] = useState(false);

  const handleResend = async () => {
    if (countdown > 0 || !email || resending) return;
    setResending(true);
    try {
      await AuthService.resendVerificationEmail(email);
      setMessage('New verification code sent!');
      setStatus('idle');
      setCountdown(60);
      const timer = setInterval(() => {
        setCountdown((prev) => {
          if (prev <= 1) {
            clearInterval(timer);
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    } catch (err) {
      setError('Resend failed. Please wait or try again later.');
    } finally {
      setResending(false);
    }
  };

  const handleVerify = async (e) => {
    e.preventDefault();
    if (otp.length !== 6) {
      setStatus('error');
      setMessage('Please enter a 6-digit code.');
      return;
    }

    setStatus('verifying');
    setMessage('');

    try {
      await AuthService.verifyEmail(email, otp);
      setStatus('success');
      setMessage('Email verified successfully! You can now log in.');
      setTimeout(() => navigate('/login'), 2000);
    } catch (err) {
      setStatus('error');
      setMessage(err.response?.data?.error || 'Verification failed. Please check the code and email.');
    }
  };

  return (
    <div className="auth-page">
      <motion.div 
        className="glass-card auth-card text-center"
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
      >
        <div style={{ width: '80px', height: '80px', background: 'hsla(var(--primary), 0.1)', color: 'hsl(var(--primary))', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 32px' }}>
          <ShieldCheck size={40} />
        </div>
        
        <h2 style={{ fontSize: '32px', fontWeight: 'bold', marginBottom: '16px' }}>Verify Account</h2>
        <p style={{ color: 'hsl(var(--text-dim))', marginBottom: '32px' }}>
          Enter the 6-digit code sent to your email.
        </p>

        <form onSubmit={handleVerify} className="auth-form text-left">
          <div className="form-group">
            <Mail size={18} className="form-icon" />
            <input 
              type="email" 
              placeholder="Your Email" 
              className="form-input"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>

          <div className="form-group" style={{ marginTop: '20px' }}>
            <input 
              type="text"
              placeholder="000000"
              className="form-input text-center"
              style={{ fontSize: '28px', letterSpacing: '6px', height: '54px' }}
              maxLength={6}
              value={otp}
              onChange={(e) => setOtp(e.target.value.replace(/[^0-9]/g, ''))}
              required
            />
          </div>

          {status === 'error' && (
            <div className="error-message" style={{ marginTop: '20px' }}>{message}</div>
          )}
          
          {status === 'success' && (
            <div style={{ color: 'hsl(var(--success))', marginTop: '20px', fontSize: '14px' }}>{message}</div>
          )}

          <Button 
            type="submit" 
            loading={status === 'verifying'} 
            style={{ width: '100%', height: '54px', fontSize: '18px', marginTop: '32px', justifyContent: 'center' }}
          >
            Verify Now
          </Button>

          <div style={{ marginTop: '20px', textAlign: 'center' }}>
            <button
              type="button"
              onClick={handleResend}
              disabled={countdown > 0 || resending}
              className="auth-link"
              style={{ 
                background: 'none', 
                border: 'none', 
                cursor: (countdown > 0 || resending) ? 'default' : 'pointer', 
                padding: 0,
                opacity: (countdown > 0 || resending) ? 0.5 : 1,
                fontSize: '14px'
              }}
            >
              {resending ? 'Resending code...' : (countdown > 0 ? `Resend code in ${countdown}s` : "Didn't receive a code? Resend")}
            </button>
          </div>
        </form>

        <div className="auth-footer" style={{ marginTop: '32px' }}>
          <p>
            Already verified? <Link to="/login" className="auth-link">Sign In</Link>
          </p>
        </div>
      </motion.div>
    </div>
  );
};
