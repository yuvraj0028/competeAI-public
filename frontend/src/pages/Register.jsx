import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { UserPlus, Mail, Lock, Building, CheckCircle2, Clock, Sparkles } from 'lucide-react';
import { AuthService, WaitlistService } from '../services/api';
import { Button } from '../components/common/Button';

export const Register = () => {
  const [formData, setFormData] = useState({
    organization_name: '',
    email: '',
    password: '',
    password_confirm: '',
    first_name: '',
    last_name: '',
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [otp, setOtp] = useState('');
  const [verifying, setVerifying] = useState(false);
  const [countdown, setCountdown] = useState(0);
  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    /* 
    // Registration is currently disabled. Preserving logic for future use.
    if (formData.password !== formData.password_confirm) {
      setError('Passwords do not match.');
      return;
    }
    */

    setLoading(true);
    setError('');

    try {
      // Use WaitlistService instead of AuthService
      await WaitlistService.join({
        first_name: formData.first_name,
        last_name: formData.last_name,
        email: formData.email,
        organization_name: formData.organization_name,
      });
      setSuccess(true);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to join waitlist. Please try again.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyOTP = async (e) => {
    e.preventDefault();
    if (otp.length !== 6) {
      setError('Please enter a 6-digit code.');
      return;
    }

    setVerifying(true);
    setError('');

    try {
      await AuthService.verifyEmail(formData.email, otp);
      navigate('/login', { 
        state: { message: 'Email verified successfully. You can now log in.' } 
      });
    } catch (err) {
      setError(err.response?.data?.error || 'Verification failed. Please check the code.');
      console.error(err);
    } finally {
      setVerifying(false);
    }
  };

  if (success) {
    return (
      <div className="auth-page">
        <motion.div 
          className="glass-card auth-card text-center"
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
        >
          <Link to="/" style={{ textDecoration: 'none', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '12px', marginBottom: '32px' }}>
            <div style={{
              width: '48px', height: '48px', borderRadius: '14px',
              background: 'linear-gradient(135deg, #a855f7, #06b6d4)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              boxShadow: '0 0 20px rgba(168, 85, 247, 0.4)',
            }}>
              <Sparkles size={24} color="white" />
            </div>
            <h1 style={{ fontSize: '28px', fontWeight: 800, margin: 0, color: 'white' }}>CompeteAI</h1>
          </Link>
          <div style={{ width: '80px', height: '80px', background: 'hsla(var(--success), 0.1)', color: 'hsl(var(--success))', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 32px' }}>
            <CheckCircle2 size={40} />
          </div>
          <h2 style={{ fontSize: '32px', fontWeight: 'bold', marginBottom: '16px' }}>You're on the list!</h2>
          <p style={{ color: 'hsl(var(--text-dim))', marginBottom: '32px', lineHeight: '1.6' }}>
            Thank you for your interest in CompeteAI. <br/>
            We've added <span style={{ color: 'white', fontWeight: 500 }}>{formData.email}</span> to our waitlist.
          </p>
          <p style={{ color: 'hsl(var(--text-dim))', marginBottom: '32px', lineHeight: '1.6' }}>
            We are currently in private beta and are onboarding new users gradually to ensure the best experience. 
            We'll reach out as soon as a spot opens up for you!
          </p>

          <Link to="/">
            <Button style={{ width: '100%', height: '54px', fontSize: '18px' }}>
              Back to Home
            </Button>
          </Link>
        </motion.div>
      </div>
    );
  }

  return (
    <div className="auth-page">
      <motion.div 
        className="glass-card auth-card"
        style={{ maxWidth: '540px' }}
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div className="auth-header">
          <Link to="/" style={{ textDecoration: 'none', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '12px', marginBottom: '24px' }}>
            <div style={{
              width: '48px', height: '48px', borderRadius: '14px',
              background: 'linear-gradient(135deg, #a855f7, #06b6d4)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              boxShadow: '0 0 20px rgba(168, 85, 247, 0.4)',
            }}>
              <Sparkles size={24} color="white" />
            </div>
            <h1 style={{ fontSize: '28px', fontWeight: 800, margin: 0, color: 'white' }}>CompeteAI</h1>
          </Link>
          <h2 className="text-gradient">Join the Waitlist</h2>
          <p>We are currently invite-only. Join the waitlist to get early access.</p>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          <div className="input-grid">
            <div className="form-group">
              <input 
                name="first_name"
                placeholder="First Name" 
                className="form-input"
                style={{ paddingLeft: '16px' }}
                value={formData.first_name}
                onChange={handleChange}
              />
            </div>
            <div className="form-group">
              <input 
                name="last_name"
                placeholder="Last Name" 
                className="form-input"
                style={{ paddingLeft: '16px' }}
                value={formData.last_name}
                onChange={handleChange}
              />
            </div>
          </div>

          <div className="form-group">
            <Building size={18} className="form-icon" />
            <input 
              name="organization_name"
              placeholder="Organization Name" 
              className="form-input"
              required
              value={formData.organization_name}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <Mail size={18} className="form-icon" />
            <input 
              name="email"
              type="email" 
              placeholder="Work Email" 
              className="form-input"
              required
              value={formData.email}
              onChange={handleChange}
            />
          </div>

          {/* Passwords hidden for waitlist flow */}
          <div style={{ display: 'none' }}>
            <div className="input-grid">
              <div className="form-group">
                <Lock size={18} className="form-icon" />
                <input 
                  name="password"
                  type="password" 
                  placeholder="Password" 
                  className="form-input"
                  value={formData.password}
                  onChange={handleChange}
                />
              </div>
              <div className="form-group">
                <Lock size={18} className="form-icon" />
                <input 
                  name="password_confirm"
                  type="password" 
                  placeholder="Confirm" 
                  className="form-input"
                  value={formData.password_confirm}
                  onChange={handleChange}
                />
              </div>
            </div>
          </div>

          {error && <div className="error-message">{error}</div>}

          <Button 
            type="submit" 
            loading={loading}
            icon={Clock}
            style={{ width: '100%', height: '54px', fontSize: '18px' }}
          >
            Join Waitlist
          </Button>
        </form>

        <div className="auth-footer">
          <p>
            Already have an account? <Link to="/login" className="auth-link">Sign In</Link>
          </p>
        </div>
      </motion.div>
    </div>
  );
};
