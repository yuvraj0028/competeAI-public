import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Mail, ArrowLeft, Lock, ShieldCheck } from 'lucide-react';
import { AuthService } from '../services/api';
import { Button } from '../components/common/Button';

export const ForgotPassword = () => {
  const [step, setStep] = useState('email'); // email, otp
  const [email, setEmail] = useState('');
  const [otp, setOtp] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [countdown, setCountdown] = useState(0);
  const navigate = useNavigate();

  const [resending, setResending] = useState(false);

  const handleResend = async () => {
    if (countdown > 0 || !email || resending) return;
    setResending(true);
    try {
      await AuthService.requestPasswordReset(email);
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

  const handleRequestOTP = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      await AuthService.requestPasswordReset(email);
      setStep('otp');
    } catch (err) {
      setError('Something went wrong. Please try again later.');
    } finally {
      setLoading(false);
    }
  };

  const handleResetPassword = async (e) => {
    e.preventDefault();
    if (password !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }
    if (otp.length !== 6) {
      setError('Please enter a 6-digit code.');
      return;
    }

    setLoading(true);
    setError('');

    try {
      await AuthService.confirmPasswordReset(email, otp, password);
      navigate('/login', {
        state: { message: 'Password reset successfully. You can now log in.' },
      });
    } catch (err) {
      setError(err.response?.data?.error || 'Reset failed. Code may be expired.');
    } finally {
      setLoading(false);
    }
  };

  if (step === 'otp') {
    return (
      <div className="auth-page">
        <motion.div 
          className="glass-card auth-card"
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
        >
          <div style={{ width: '80px', height: '80px', background: 'hsla(var(--primary), 0.1)', color: 'hsl(var(--primary))', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 32px' }}>
            <ShieldCheck size={40} />
          </div>

          <div className="auth-header text-center">
            <h2>Enter Reset Code</h2>
            <p>
              We sent a 6-digit code to <br/>
              <span style={{ color: 'white', fontWeight: 500 }}>{email}</span>
            </p>
          </div>

          <form onSubmit={handleResetPassword} className="auth-form">
            <div className="form-group" style={{ marginBottom: '20px' }}>
              <input 
                type="text"
                placeholder="000000"
                className="form-input text-center"
                style={{ fontSize: '28px', letterSpacing: '6px', height: '56px' }}
                maxLength={6}
                value={otp}
                onChange={(e) => setOtp(e.target.value.replace(/[^0-9]/g, ''))}
                required
              />
            </div>

            <div className="form-group">
              <Lock size={18} className="form-icon" />
              <input 
                type="password" 
                placeholder="New Password" 
                className="form-input"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>

            <div className="form-group">
              <Lock size={18} className="form-icon" />
              <input 
                type="password" 
                placeholder="Confirm New Password" 
                className="form-input"
                required
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
              />
            </div>

            {error && <div className="error-message">{error}</div>}

            <Button 
              type="submit" 
              loading={loading}
              style={{ width: '100%', height: '48px', fontSize: '16px', marginTop: '8px' }}
            >
              Reset Password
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

          <div style={{ marginTop: '32px', textAlign: 'center' }}>
            <button 
              onClick={() => { setStep('email'); setError(''); }}
              className="auth-link"
              style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 0 }}
            >
              <ArrowLeft size={14} style={{ display: 'inline', marginRight: '6px', verticalAlign: 'middle' }} />
              Use a different email
            </button>
          </div>
        </motion.div>
      </div>
    );
  }

  return (
    <div className="auth-page">
      <motion.div 
        className="glass-card auth-card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div className="auth-header">
          <Link to="/login" style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', color: 'rgba(255,255,255,0.4)', textDecoration: 'none', marginBottom: '24px', fontSize: '14px' }}>
            <ArrowLeft size={14} /> Back to Login
          </Link>
          <h2>Forgot Password?</h2>
          <p>Enter your email and we'll send you a code to reset your password.</p>
        </div>

        <form onSubmit={handleRequestOTP} className="auth-form">
          <div className="form-group">
            <Mail size={18} className="form-icon" />
            <input 
              type="email" 
              placeholder="Email Address" 
              className="form-input"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>

          {error && <div className="error-message">{error}</div>}

          <Button 
            type="submit" 
            loading={loading}
            style={{ width: '100%', height: '48px', fontSize: '16px' }}
          >
            Send Reset Code
          </Button>
        </form>
      </motion.div>
    </div>
  );
};
