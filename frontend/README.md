# Frontend: React SPA

This directory contains the user interface for CompeteAI, built as a single-page application with React 19 and Vite 8.

## Architecture

- **Framework**: React 19 with functional components and hooks
- **Build Tool**: Vite 8
- **Routing**: `react-router-dom` for client-side routing
- **HTTP Client**: Axios with response interceptors for JWT refresh and standardized response unwrapping
- **Animations**: framer-motion for transitions and micro-interactions
- **Postinstall**: `patch-recharts-es-toolkit.js` resolves a known Vite dependency cache issue between `es-toolkit` and `recharts`

## Key Features

### Competitor & URL Lifecycle Management
- Soft-delete deactivates monitoring without destroying data
- "Show Inactive" toggle on Competitors list and Competitor Detail page
- "Reactivate" button restores soft-deleted entities
- Inactive items display "INACTIVE" badge with muted styling

### URL Auto-Discovery Wizard
Scan competitor domains to discover monitorable pages via sitemap parsing, navigation extraction, and common path probing. Discovered URLs shown in a selectable grid with Select All / Deselect All controls. Rate limited: 5 discovery scans/min, 10 bulk submissions/min.

### Ad Relevance Toggle
Green "Relevant Only" toggle on the Ads page controls the `?relevant_only=` query parameter. Default ON shows only ads classified as relevant by the two-phase domain/Gemini classifier.

### Slack Integration
Settings -> Integrations tab. OAuth install flow with per-org token management. Post-auth redirect to `/settings?slack=connected` triggers success toast. Channel subscription management with checkboxes per notification type.

### RFP Assistant
Drag-and-drop file upload accepting PDF, DOCX, and TXT. Client-side validation: extension whitelist, 15 MB limit, 100k char limit. Three UI states: welcome, loading, results. Pre-built suggestion chips for follow-up queries.

### Trend Analytics Dashboard
Five Recharts visualizations in a responsive 2-column grid:
- **SignalFrequencyChart** - Color-coded line chart per competitor
- **CompetitorHeatmap** - Activity heatmap
- **AdTrajectoryChart** - Monthly ad volume bar chart
- **PricingTimeline** - Impact-colored pricing event cards
- **MarketPulseCard** - Composite 0-100 score with weighted breakdown

Collapses to single column at 1024px.

### Win/Loss Analysis
Deal outcome tracking with AI-powered insights:
- **OutcomeForm** - Modal for logging won/lost deals
- **OutcomeTable** - Scrollable outcome list
- **CompetitorBreakdown** - Per-competitor stat cards with win rates
- **InsightCards** - Type-colored insight cards (pattern/strategy/recommendation)

### Predictions Page
Filterable grid of AI-generated predictions across 5 categories (pricing, feature, messaging, expansion, hiring). Confidence bars, timeframe, reasoning, and supporting signal references. Dismiss support. Collapses to single column at 768px.

### Weekly Digest Trigger
Settings -> Notifications tab includes a compact "Send Digest" button for on-demand email dispatch (5/min rate limited).

### Responsive Design
Three breakpoints: 1024px, 768px, 480px. All pages adapt layout, grid columns, padding, and typography. Fixed bottom navigation bar (5 items) appears at <=1024px when sidebar is hidden. `main-content` gets `padding-bottom: 64px` to prevent content clipping.

### Native Select Dropdowns
`<select className="glass-select">` uses `appearance: none` with inline SVG chevron. Mobile: `width: 100%` with `box-sizing: border-box` prevents overflow.

### AI Usage Dashboard
Settings -> AI Usage tab displays three tracking cards:
- **Competitor Slots**: Active count vs plan limit
- **Daily AI Budget**: Current 24-hour consumption with progress bar
- **Monthly Allowance**: Cumulative monthly usage

### Cookie-Based JWT Authentication
Access and refresh tokens stored in httpOnly cookies. Axios interceptor handles automatic token refresh on 401 responses.

## Local Development

### Prerequisites
Node.js v18+

### 1. Environment
Create `.env`:
```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

Environment variables must be prefixed with `VITE_` to be exposed to the client bundle.

### 2. Install & Run
```bash
npm install
npm run dev
```

### 3. Access
- Local UI: `http://localhost:5173`

## Production Deployment (Vercel)

Link the repository; Vercel detects Vite configuration automatically. The `vercel.json` file contains SPA rewrite rules to route all non-asset requests to `/index.html`, preventing 404 errors on sub-route refreshes.

## Key Files

| File | Purpose |
|------|---------|
| `src/pages/Chat.jsx` | AI Chat Agent with SSE streaming, session sidebar, markdown rendering, 10 intent types |
| `src/pages/Analytics.jsx` | Trend Analytics with 5 Recharts visualizations |
| `src/pages/WinLoss.jsx` | Win/Loss analysis with deal forms, insight cards |
| `src/services/api.js` | Axios instance, interceptors, all service definitions |
| `src/components/analytics/` | Chart components (SignalFrequency, CompetitorHeatmap, AdTrajectory, PricingTimeline, MarketPulse) |
| `src/components/winloss/` | OutcomeForm, OutcomeTable, CompetitorBreakdown, InsightCards |
| `src/pages/Competitors.jsx` | Competitor list with deactivation/reactivation |
| `src/pages/CompetitorDetail.jsx` | URL management, mobile 2-row layout, compact stats |
| `src/pages/Ads.jsx` | Ad intelligence with relevance toggle, responsive filter row |
| `src/pages/Signals.jsx` | AI-classified signal feed with mobile-optimized cards |
| `src/pages/Battlecards.jsx` | Battlecard viewer with PDF export, AI Insights tab |
| `src/pages/Settings.jsx` | AI context, alerts, notifications, usage, digest, Slack integration |
| `src/pages/RfpAssistant.jsx` | RFP analysis with file upload, per-competitor suggestions |
| `src/pages/Predictions.jsx` | Filterable prediction grid, generate/dismiss |
| `src/components/layout/TopNav.jsx` | Global search across 12 entity types, notification dropdown |
| `src/components/layout/Sidebar.jsx` | Navigation with 4 grouped sections (Monitor, Research, Analyze, Tools) |
| `src/components/layout/BottomNav.jsx` | Fixed mobile bottom navigation |
| `src/index.css` | Global design system with CSS custom properties |
| `src/components/ProtectedRoute.jsx` | Auth route guard |

## Component Structure

```
src/
├── components/
│   ├── layout/        # Layout.jsx, Sidebar.jsx, TopNav.jsx, BottomNav.jsx
│   ├── analytics/     # Recharts chart components
│   ├── winloss/       # OutcomeForm, OutcomeTable, CompetitorBreakdown, InsightCards
│   ├── rfp/           # FileUpload, RfpResult, CompetitorSection
│   ├── predictions/   # PredictionCard, PredictionPanel
│   ├── slack/         # InstallButton, ChannelSubscriptions
│   ├── discovery/     # DiscoveryWizard
│   └── common/        # Button, StatusModal
├── pages/             # Route-level page components
├── services/          # api.js
├── App.jsx            # Root routing
└── index.css          # Global design system
```
