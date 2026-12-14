import React from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Zap, Shield, Brain, BarChart3, ArrowRight, Sparkles,
  CheckCircle, Quote, ExternalLink, Menu, X, Star,
  Layers, Globe, Bell, TrendingUp, Users, MessageSquare,
  MessageCircle, Trophy, Mail, Gauge, FileText, BotMessageSquare
} from 'lucide-react';
import { AuthService } from '../services/api';

const fadeUp = {
  initial: { opacity: 0, y: 30 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true, margin: '-80px' },
  transition: { duration: 0.6 },
};

const stagger = {
  initial: { opacity: 0, y: 20 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true },
  transition: { staggerChildren: 0.1, delayChildren: 0.2 },
};

const TestimonialCard = ({ quote, author, role, company, rating }) => (
  <motion.div className="testimonial-card"
    initial={{ opacity: 0, y: 20 }}
    whileInView={{ opacity: 1, y: 0 }}
    viewport={{ once: true }}
  >
    <div className="testimonial-stars">
      {Array.from({ length: rating }).map((_, i) => (
        <Star key={i} size={14} fill="currentColor" />
      ))}
    </div>
    <p className="testimonial-quote">"{quote}"</p>
    <div className="testimonial-author">
      <div className="testimonial-avatar">{author[0]}</div>
      <div>
        <div className="testimonial-name">{author}</div>
        <div className="testimonial-role">{role}, {company}</div>
      </div>
    </div>
  </motion.div>
);

const FeatureSection = ({ icon, title, desc, features, reversed, variant }) => {
  const visual = variant || 'bars';

  const barVisual = (
    <div className="feature-deep-graphic">
      <div className="graphic-grid">
        {[60, 80, 45, 90, 55, 75].map((h, i) => (
          <div key={i} className="graphic-bar" style={{ height: `${h}%`, animationDelay: `${i * 0.2}s` }} />
        ))}
      </div>
    </div>
  );

  const pulsarVisual = (
    <div className="feature-deep-graphic">
      <div className="pulsar-grid">
        {[0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => (
          <div key={i} className="pulsar-dot" style={{ animationDelay: `${i * 0.12}s` }} />
        ))}
      </div>
    </div>
  );

  const ringVisual = (
    <div className="feature-deep-graphic ring-graphic">
      <div className="ring-container">
        <div className="ring ring-outer" />
        <div className="ring ring-middle" />
        <div className="ring ring-inner" />
        <div className="ring-center-icon">{icon}</div>
      </div>
    </div>
  );

  const gridVisual = (
    <div className="feature-deep-graphic">
      <div className="metric-grid">
        {[['Ad Reach', '2.4M'], ['CTR', '3.2%'], ['Spend', '$84K'], ['Frequency', '4.1']].map(([label, val], i) => (
          <div key={i} className="metric-cell" style={{ animationDelay: `${i * 0.15}s` }}>
            <span className="metric-cell-value">{val}</span>
            <span className="metric-cell-label">{label}</span>
          </div>
        ))}
      </div>
    </div>
  );

  const waveVisual = (
    <div className="feature-deep-graphic">
      <div className="wave-container">
        <svg viewBox="0 0 300 120" className="wave-svg">
          <path className="wave-path wave-path-1" d="M0,60 Q37.5,20 75,60 T150,60 T225,60 T300,60" fill="none" />
          <path className="wave-path wave-path-2" d="M0,70 Q37.5,30 75,70 T150,70 T225,70 T300,70" fill="none" />
          <path className="wave-path wave-path-3" d="M0,50 Q37.5,10 75,50 T150,50 T225,50 T300,50" fill="none" />
        </svg>
        <div className="wave-dots">
          {[20, 70, 120, 170, 220, 270].map((x, i) => (
            <div key={i} className="wave-dot" style={{ left: `${x / 3}%`, animationDelay: `${i * 0.3}s` }} />
          ))}
        </div>
      </div>
    </div>
  );

  const nodesVisual = (
    <div className="feature-deep-graphic">
      <div className="nodes-container">
        <svg viewBox="0 0 200 160" className="nodes-svg">
          <line x1="100" y1="20" x2="40" y2="80" className="nodes-line" />
          <line x1="100" y1="20" x2="160" y2="80" className="nodes-line" />
          <line x1="40" y1="80" x2="100" y2="140" className="nodes-line" />
          <line x1="160" y1="80" x2="100" y2="140" className="nodes-line" />
          <line x1="40" y1="80" x2="160" y2="80" className="nodes-line" />
          <line x1="100" y1="20" x2="100" y2="140" className="nodes-line" />
        </svg>
        <div className="nodes-dots">
          <div className="nodes-dot nodes-dot-top" />
          <div className="nodes-dot nodes-dot-mid" />
          <div className="nodes-dot nodes-dot-bot" />
          <div className="nodes-dot nodes-dot-left" />
          <div className="nodes-dot nodes-dot-right" />
        </div>
      </div>
    </div>
  );

  const layersVisual = (
    <div className="feature-deep-graphic">
      <div className="digest-container">
        <div className="digest-envelope">
          <svg viewBox="0 0 40 32" className="digest-envelope-icon">
            <rect x="2" y="4" width="36" height="24" rx="3" fill="none" stroke="currentColor" strokeWidth="1.5" />
            <path d="M2 8l18 12L38 8" fill="none" stroke="currentColor" strokeWidth="1.5" />
          </svg>
        </div>
        <div className="digest-lines">
          {[70, 90, 50, 80, 60].map((w, i) => (
            <div key={i} className="digest-line" style={{ width: `${w}%`, animationDelay: `${i * 0.15}s` }} />
          ))}
        </div>
      </div>
    </div>
  );

  const docsVisual = (
    <div className="feature-deep-graphic">
      <div className="docs-container">
        <div className="docs-page">
          <div className="docs-header-line" />
          <div className="docs-section">
            {[80, 60, 90, 70].map((w, i) => (
              <div key={i} className="docs-line" style={{ width: `${w}%`, animationDelay: `${i * 0.15}s` }} />
            ))}
          </div>
          <div className="docs-section">
            {[70, 85, 55, 75, 65].map((w, i) => (
              <div key={i} className="docs-line docs-line-alt" style={{ width: `${w}%`, animationDelay: `${i * 0.12}s` }} />
            ))}
          </div>
          <div className="docs-highlight" />
          <div className="docs-check-row">
            <div className="docs-check-dot" />
            <div className="docs-check-line" style={{ width: '60%' }} />
          </div>
          <div className="docs-check-row">
            <div className="docs-check-dot" />
            <div className="docs-check-line" style={{ width: '75%' }} />
          </div>
        </div>
      </div>
    </div>
  );

  const arrowVisual = (
    <div className="feature-deep-graphic" style={{ alignItems: 'center', justifyContent: 'center' }}>
      <div className="predict-bars">
        {[
          { label: 'Pricing', pct: 88 },
          { label: 'Product', pct: 62 },
          { label: 'Market', pct: 94 },
          { label: 'Hiring', pct: 71 },
        ].map((item, i) => (
          <div key={i} className="predict-row" style={{ animationDelay: `${i * 0.12}s` }}>
            <span className="predict-label">{item.label}</span>
            <div className="predict-track">
              <div className="predict-fill" style={{ width: `${item.pct}%` }} />
            </div>
            <span className="predict-pct">{item.pct}%</span>
          </div>
        ))}
      </div>
    </div>
  );

  const slackChatVisual = (
    <div className="feature-deep-graphic">
      <div className="slack-chat">
        <div className="slack-chat-header">
          <div className="slack-chat-hash">#</div>
          <div className="slack-chat-header-text">
            <span className="slack-chat-channel">competitive-intel</span>
            <span className="slack-chat-typing">CompeteAI is typing...</span>
          </div>
        </div>
        <div className="slack-chat-messages">
          {[
            { icon: 'zap', color: '#ECB22E', text: 'Win rate shift detected — your close rate improved 8% against main competitor', time: '5h ago', badge: 'INSIGHT' },
          ].map((msg, i) => (
            <div key={i} className="slack-chat-msg" style={{ animationDelay: `${i * 0.25}s` }}>
              <div className="slack-chat-msg-avatar" style={{ background: msg.color }} />
              <div className="slack-chat-msg-body">
                <div className="slack-chat-msg-header">
                  <span className="slack-chat-msg-bot">CompeteAI</span>
                  <span className="slack-chat-msg-badge" style={{ background: `${msg.color}20`, color: msg.color }}>{msg.badge}</span>
                  <span className="slack-chat-msg-time">{msg.time}</span>
                </div>
                <p className="slack-chat-msg-text">{msg.text}</p>
                <div className="slack-chat-msg-reactions">
                  <span className="slack-chat-reaction">👀 2</span>
                  <span className="slack-chat-reaction">🚀 1</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );

  const visuals = { bars: barVisual, pulsar: pulsarVisual, ring: ringVisual, grid: gridVisual, wave: waveVisual, nodes: nodesVisual, layers: layersVisual, docs: docsVisual, arrow: arrowVisual, pulse: slackChatVisual };
  const selectedVisual = visuals[visual] || barVisual;

  return (
    <section className="feature-deep-section">
      <div className={`feature-deep-inner ${reversed ? 'feature-deep-reversed' : ''}`}>
        <motion.div className="feature-deep-content" {...fadeUp}>
          <div className="feature-deep-icon">{icon}</div>
          <h2 className="feature-deep-title">{title}</h2>
          <p className="feature-deep-desc">{desc}</p>
          <ul className="feature-deep-list">
            {features.map((f, i) => (
              <li key={i}>
                <CheckCircle size={18} className="feature-deep-check" />
                <span>{f}</span>
              </li>
            ))}
          </ul>
        </motion.div>
        <motion.div className="feature-deep-visual"
          initial={{ opacity: 0, scale: 0.95 }}
          whileInView={{ opacity: 1, scale: 1 }}
          viewport={{ once: true }}
        >
          {selectedVisual}
        </motion.div>
      </div>
    </section>
  );
};

export const Landing = () => {
  const [menuOpen, setMenuOpen] = React.useState(false);

  return (
    <div className="landing-page">
      {/* ── Navigation ── */}
      <nav className="landing-nav">
        <div className="landing-nav-container">
          <Link to="/" className="landing-logo" aria-label="CompeteAI Home">
            <div className="landing-logo-icon">
              <Sparkles size={20} />
            </div>
            <span className="landing-logo-text">CompeteAI</span>
          </Link>

          <button className="landing-mobile-toggle" onClick={() => setMenuOpen(!menuOpen)} aria-label="Toggle menu">
            {menuOpen ? <X size={24} /> : <Menu size={24} />}
          </button>

          <div className={`landing-nav-right ${menuOpen ? 'landing-nav-open' : ''}`}>
            <div className="landing-nav-links">
              <a href="#platform" className="landing-nav-link" onClick={(e) => { e.preventDefault(); document.getElementById('platform')?.scrollIntoView({ behavior: 'smooth' }); setMenuOpen(false); }}>Platform</a>
              <a href="#features" className="landing-nav-link" onClick={(e) => { e.preventDefault(); document.getElementById('features')?.scrollIntoView({ behavior: 'smooth' }); setMenuOpen(false); }}>Features</a>
              <a href="#testimonials" className="landing-nav-link" onClick={(e) => { e.preventDefault(); document.getElementById('testimonials')?.scrollIntoView({ behavior: 'smooth' }); setMenuOpen(false); }}>Testimonials</a>
            </div>
            {AuthService.isAuthenticated() ? (
              <Link to="/dashboard" className="btn-landing-cta nav-cta" onClick={() => setMenuOpen(false)}>Dashboard</Link>
            ) : (
              <div className="landing-nav-auth">
                <Link to="/login" className="landing-nav-link" onClick={() => setMenuOpen(false)}>Log In</Link>
                <Link to="/register" className="btn-landing-cta nav-cta" onClick={() => setMenuOpen(false)}>Get Early Access</Link>
              </div>
            )}
          </div>
        </div>
      </nav>

      {/* ── Hero ── */}
      <section className="landing-hero" aria-label="Hero">
        <div className="hero-gradient-1" />
        <div className="hero-gradient-2" />
        <div className="hero-grid-bg" />

        <div className="hero-content">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <motion.span
              className="hero-badge"
              animate={{ boxShadow: ['0 0 0px rgba(168, 85, 247, 0)', '0 0 20px rgba(168, 85, 247, 0.3)', '0 0 0px rgba(168, 85, 247, 0)'] }}
              transition={{ duration: 3, repeat: Infinity }}
            >
              <Sparkles size={14} />
              AI-Powered Competitive Intelligence
            </motion.span>

            <h1 className="hero-title">
              Know your competitors <br />
              <span className="text-gradient">before they know themselves.</span>
            </h1>

            <p className="hero-subtitle">
              CompeteAI monitors competitor websites, tracks Meta ad campaigns, detects strategic
              signals with Gemini AI, generates battlecards, analyzes win/loss patterns, delivers
              weekly digests, and provides an agentic AI chat — so your team always wins.
            </p>

            <div className="hero-actions">
              {AuthService.isAuthenticated() ? (
                <Link to="/dashboard" className="btn-landing-cta hero-cta">
                  Go to Dashboard <ArrowRight size={18} />
                </Link>
              ) : (
                <>
                  <Link to="/register" className="btn-landing-cta hero-cta">
                    Get Early Access <ArrowRight size={18} />
                  </Link>
                  <a href="#platform" className="btn-landing-demo">
                    See How It Works
                  </a>
                </>
              )}
            </div>

            <div className="hero-social-proof">
              <div className="hero-avatars">
                {['PM', 'TL', 'SK', 'RJ'].map((init, i) => (
                  <div key={i} className="hero-avatar" style={{ marginLeft: i ? '-8px' : 0, zIndex: 4 - i }}>
                    {init}
                  </div>
                ))}
              </div>
              <span className="hero-social-text">
                Join <strong>1,000+</strong> competitive pros on the waitlist
              </span>
            </div>
          </motion.div>

          <motion.div className="hero-mockup"
            initial={{ opacity: 0, y: 40 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.3 }}
          >
            <div className="mockup-frame">
              <div className="mockup-header">
                <div className="mockup-dots">
                  <span /><span /><span />
                </div>
                <div className="mockup-tabs">
                  <span className="mockup-tab active">Dashboard</span>
                  <span className="mockup-tab">Signals</span>
                  <span className="mockup-tab">Battlecards</span>
                </div>
              </div>
              <div className="mockup-body">
                <div className="mockup-sidebar">
                  <div className="mockup-sidebar-item active" />
                  <div className="mockup-sidebar-item" />
                  <div className="mockup-sidebar-item" />
                  <div className="mockup-sidebar-item" />
                </div>
                <div className="mockup-main">
                  <div className="mockup-row">
                    <div className="mockup-card" style={{ width: '55%' }}>
                      <div className="mockup-card-header" />
                      <div className="mockup-card-line" />
                      <div className="mockup-card-line short" />
                      <div className="mockup-card-line" />
                    </div>
                    <div className="mockup-card" style={{ width: '40%' }}>
                      <div className="mockup-card-header" />
                      <div className="mockup-card-line" />
                      <div className="mockup-card-line short" />
                    </div>
                  </div>
                  <div className="mockup-row">
                    <div className="mockup-card wide">
                      <div className="mockup-card-header" />
                      <div className="mockup-bar-chart">
                        <div className="mockup-bar" style={{ height: '40px' }} />
                        <div className="mockup-bar" style={{ height: '70px' }} />
                        <div className="mockup-bar" style={{ height: '55px' }} />
                        <div className="mockup-bar" style={{ height: '85px' }} />
                        <div className="mockup-bar" style={{ height: '60px' }} />
                        <div className="mockup-bar" style={{ height: '45px' }} />
                        <div className="mockup-bar" style={{ height: '75px' }} />
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* ── Trusted By ── */}
      <section className="trusted-section" aria-label="Trusted by">
        <p className="trusted-label">Built for competitive teams everywhere</p>
        <div className="trusted-logos">
          {['Product Teams', 'Sales Teams', 'Marketing Teams', 'Growth Teams', 'Startups', 'Enterprises'].map((name, i) => (
            <motion.div key={i} className="trusted-logo"
              initial={{ opacity: 0 }}
              whileInView={{ opacity: 1 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.1 }}
            >
              {name}
            </motion.div>
          ))}
        </div>
      </section>

      {/* ── Stats ── */}
      <section className="stats-section" aria-label="Platform stats">
        <div className="stats-grid">
          {[
            { value: '100%', label: 'API-Powered', desc: 'No manual scraping' },
            { value: '24/7', label: 'Monitoring', desc: 'Always watching' },
            { value: '<1min', label: 'Signal Latency', desc: 'Real-time alerts' },
            { value: '12+', label: 'Sources', desc: 'Websites, ads, reviews' },
          ].map((s, i) => (
            <motion.div key={i} className="stat-item"
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.1 }}
            >
              <div className="stat-value">{s.value}</div>
              <div className="stat-label">{s.label}</div>
              <div className="stat-desc">{s.desc}</div>
            </motion.div>
          ))}
        </div>
      </section>

      {/* ── Platform Sections ── */}
      <section id="platform" className="platform-section" aria-label="Platform capabilities">
        <FeatureSection
          icon={<Globe size={28} />}
          title="Website &amp; Ad Intelligence"
          desc="Automatically track every move your competitors make — from website changes to Meta ad campaigns."
          features={[
            'Playwright-powered website monitoring with diff detection',
            'Meta Ad Library scraping with AI creative analysis',
            'Auto-discovery of competitor URLs via sitemaps and navigation',
            'Self-healing pipeline with circuit breakers and adaptive throttling',
          ]}
          variant="bars"
        />
        <FeatureSection
          icon={<Brain size={28} />}
          title="AI Signal Classification"
          desc="Gemini-powered analysis converts raw changes into actionable competitive signals ranked by impact."
          features={[
            'Pricing shifts, feature launches, messaging pivots detected automatically',
            'Severity scoring: Low → Critical with AI-generated talking points',
            'No hallucination — AI stays generic unless org context is configured',
            'Self-retrying pipeline recovers from transient Gemini failures',
          ]}
          reversed
          variant="pulsar"
        />
        <FeatureSection
          icon={<Shield size={28} />}
          title="Tactical Battlecards &amp; Alerts"
          desc="Auto-generated battlecards keep your sales team armed with the latest competitive intelligence."
          features={[
            'One unified battlecard per competitor, continuously updated',
            'PDF export with dynamic content for deal rooms and enablement',
            'Email alerts with Brevo delivery for HIGH/CRITICAL signals',
            'Token budget enforcement with daily + monthly limits',
          ]}
          variant="ring"
        />
        <FeatureSection
          icon={<MessageCircle size={28} />}
          title="Vantage — Agentic AI Chat"
          desc="Chat with an agentic AI assistant that has full context of your competitive landscape, signals, and battlecards."
          features={[
            'Natural language queries about competitors and market moves',
            'Pulls real-time data from signals, battlecards, and ad intelligence',
            'RAG-powered responses grounded in your org\'s competitive context',
            'Session history for ongoing competitive research threads',
          ]}
          reversed
          variant="grid"
        />
        <FeatureSection
          icon={<BarChart3 size={28} />}
          title="Trend Analytics Dashboard"
          desc="Visualize competitive intelligence trends with interactive charts and a composite market pulse score."
          features={[
            'Signal frequency line charts over custom date ranges (7d/30d/90d)',
            'Competitor activity heatmaps with per-competitor breakdowns',
            'Ad trajectory tracking and pricing change timelines',
            'Market Pulse composite score (0-100) weighting velocity, breadth, ads, and severity',
          ]}
          variant="wave"
        />
        <FeatureSection
          icon={<Trophy size={28} />}
          title="Win/Loss Analysis"
          desc="Log deal outcomes and get AI-powered competitive insights that automatically update your battlecards."
          features={[
            'Track wins and losses per competitor with deal values and reasons',
            'AI identifies loss patterns, winning strategies, and competitor threat levels',
            'Auto-generated insights appended to battlecard content',
            'Per-competitor win rate breakdown with trend visualization',
          ]}
          reversed
          variant="nodes"
        />
        <FeatureSection
          icon={<Mail size={28} />}
          title="Weekly Digest Email"
          desc="Get a curated weekly digest delivered to your inbox every Monday with the most important competitive moves."
          features={[
            'Top 5 signals ranked by business impact with AI-written summaries',
            'Competitor activity summary — one paragraph per active competitor',
            'New ad campaigns detected with creative angle analysis',
            'Executive briefing section: "What This Means For Us"',
          ]}
          variant="layers"
        />
        <FeatureSection
          icon={<FileText size={28} />}
          title="RFP Assistant"
          desc="Upload RFPs and get AI-powered competitive analysis with win strategies tailored to each competitor."
          features={[
            'Drag-and-drop PDF, DOCX, or TXT upload with instant parsing',
            'AI identifies competitive differentiation opportunities per requirement',
            'Win probability scoring with per-competitor response strategies',
            'Gemini-powered analysis grounded in your battlecards and signal history',
          ]}
          reversed
          variant="docs"
        />
        <FeatureSection
          icon={<Gauge size={28} />}
          title="Predictive Moves"
          desc="AI predicts competitor moves 90 days ahead with confidence scoring and actionable counter-strategies."
          features={[
            'Five prediction categories: pricing, product, partnership, market, hiring',
            'Confidence scoring (0-100%) with supporting signal evidence',
            'Notifications when a prediction exceeds 80% confidence threshold',
            'Weekly AI batch analysis of signal history and battlecard context',
          ]}
          variant="arrow"
        />
        <FeatureSection
          icon={<BotMessageSquare size={28} />}
          title="Slack Integration"
          desc="Get signal alerts, daily digests, and predictions delivered straight to your Slack channels."
          features={[
            'OAuth-based workspace installation with per-channel subscriptions',
            'Signal alerts for HIGH/CRITICAL competitive moves in real time',
            'Daily pulse summaries and weekly digest notifications',
            'Slash commands: /compete check, signals, pulse, digest, wins',
          ]}
          reversed
          variant="pulse"
        />
      </section>

      {/* ── Testimonials ── */}
      <section id="testimonials" className="testimonials-section" aria-label="Testimonials">
        <motion.div className="testimonials-header" {...fadeUp}>
          <h2>Loved by <span className="text-gradient">competitive teams</span></h2>
          <p>See what early adopters are saying about CompeteAI.</p>
        </motion.div>

        <div className="testimonials-grid">
          <TestimonialCard
            quote="CompeteAI caught a pricing change from our biggest competitor within 2 minutes of them updating their page. We adjusted our pitch before the market even noticed."
            author="P. M."
            role="Director of Product Marketing"
            company="SaaS Company"
            rating={5}
          />
          <TestimonialCard
            quote="The battlecards are incredible. What used to take my team 3 days to research and write is now generated in seconds — and the AI talking points are actually good."
            author="S. K."
            role="VP, Competitive Intelligence"
            company="Enterprise Tech"
            rating={5}
          />
          <TestimonialCard
            quote="We evaluated the big enterprise CI platforms. CompeteAI gives us comparable functionality at a fraction of the price. The Meta ad surveillance alone is worth it."
            author="M. W."
            role="CEO"
            company="Growth Stage Startup"
            rating={5}
          />
        </div>
      </section>

      {/* ── Final CTA ── */}
      <section className="cta-section" aria-label="Call to action">
        <div className="cta-gradient" />
        <motion.div className="cta-content" {...fadeUp}>
          <h2>Ready to gain the <span className="text-gradient">unfair advantage</span>?</h2>
          <p>Join thousands of competitive professionals already using CompeteAI to win more deals.</p>
          {AuthService.isAuthenticated() ? (
            <Link to="/dashboard" className="btn-landing-cta cta-btn">
              Go to Dashboard <ArrowRight size={18} />
            </Link>
          ) : (
            <Link to="/register" className="btn-landing-cta cta-btn">
              Get Early Access <ArrowRight size={18} />
            </Link>
          )}
          <p className="cta-footnote">No credit card required. Invite-only beta.</p>
        </motion.div>
      </section>

      {/* ── Footer ── */}
      <footer className="landing-footer" aria-label="Footer">
        <div className="footer-grid">
          <div className="footer-brand">
            <div className="landing-logo">
              <div className="landing-logo-icon" style={{ width: 32, height: 32 }}>
                <Sparkles size={16} />
              </div>
              <span className="landing-logo-text" style={{ fontSize: 18 }}>CompeteAI</span>
            </div>
            <p className="footer-brand-desc">
              Autonomous competitive intelligence for modern go-to-market teams.
            </p>
            <div className="footer-social">
              <a href="#" aria-label="Twitter"><TrendingUp size={18} /></a>
              <a href="#" aria-label="LinkedIn"><Users size={18} /></a>
              <a href="#" aria-label="GitHub"><ExternalLink size={18} /></a>
            </div>
          </div>
          <div className="footer-col">
            <h4>Platform</h4>
            <Link to="/" className="footer-link">Website Monitoring</Link>
            <Link to="/" className="footer-link">Ad Surveillance</Link>
            <Link to="/" className="footer-link">Signal Detection</Link>
            <Link to="/" className="footer-link">Battlecards</Link>
            <Link to="/" className="footer-link">Vantage AI Chat</Link>
            <Link to="/" className="footer-link">Trend Analytics</Link>
            <Link to="/" className="footer-link">Win/Loss Analysis</Link>
            <Link to="/" className="footer-link">Weekly Digest</Link>
          </div>
          <div className="footer-col">
            <h4>Resources</h4>
            <a href="#" className="footer-link">Documentation</a>
            <a href="#" className="footer-link">API Reference</a>
            <a href="#" className="footer-link">Blog</a>
            <a href="#" className="footer-link">Changelog</a>
          </div>
          <div className="footer-col">
            <h4>Company</h4>
            <a href="#" className="footer-link">About</a>
            <a href="#" className="footer-link">Careers</a>
            <a href="#" className="footer-link">Privacy</a>
            <a href="#" className="footer-link">Terms</a>
          </div>
        </div>
        <div className="footer-bottom">
          <span>&copy; {new Date().getFullYear()} CompeteAI. All rights reserved.</span>
        </div>
      </footer>
    </div>
  );
};
