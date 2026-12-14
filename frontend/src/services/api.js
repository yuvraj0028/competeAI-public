import axios from 'axios';

const isLocal = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
// In production, we MUST use the relative path so Vercel proxies it to Render (first-party cookies)
const API_URL = isLocal ? (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1') : '/api/v1';
const API_ORIGIN = API_URL.replace(/\/api\/v1.*$/, '').replace(/^http:/, 'ws:').replace(/^https:/, 'wss:');

const apiClient = axios.create({
  baseURL: API_URL,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor removed - tokens are now handled via cookies automatically.

// Response interceptor to unwrap standardized API format
apiClient.interceptors.response.use(
  (response) => {
    if (response.data && typeof response.data === 'object' && 'success' in response.data) {
      if (response.data.success) {
        return response.data.data !== undefined
          ? { ...response, data: response.data.data }
          : response;
      }
    }
    return response;
  },
  async (error) => {
    if (error.response && error.response.data && error.response.data.error) {
      error.message = error.response.data.error;
    }

    const originalRequest = error.config;

    // If error is 401 and not already a retry or a login/refresh request
    if (
      error.response &&
      error.response.status === 401 &&
      !originalRequest._retry &&
      !originalRequest.url.includes('/auth/login/') &&
      !originalRequest.url.includes('/auth/token/refresh/')
    ) {
      originalRequest._retry = true;

      try {
        await AuthService.refreshToken();
        return apiClient(originalRequest);
      } catch (refreshError) {
        console.error('Token refresh failed', refreshError);
        AuthService.logout(false); // Don't call API again if refresh fails
        return Promise.reject(refreshError);
      }
    }
    return Promise.reject(error);
  }
);

export const WS_BASE_URL = API_ORIGIN;

export const AuthService = {
  verifyEmail: async (email, otp) => {
    const response = await apiClient.post('/auth/verify-email/', { email, otp });
    return response.data;
  },

  resendVerificationEmail: async (email) => {
    const response = await apiClient.post('/auth/verify-email/resend/', { email });
    return response.data;
  },

  requestPasswordReset: async (email) => {
    const response = await apiClient.post('/auth/password-reset/request/', { email });
    return response.data;
  },

  confirmPasswordReset: async (email, otp, password) => {
    const response = await apiClient.post('/auth/password-reset/confirm/', { email, otp, password });
    return response.data;
  },

  login: async (email, password) => {
    const response = await apiClient.post('/auth/login/', { email, password });
    if (response.data.user) {
      localStorage.setItem('user', JSON.stringify(response.data.user));
    }
    return response.data;
  },

  refreshToken: async () => {
    // Backend reads refresh_token from cookies and sets a new access_token cookie
    const response = await apiClient.post('/auth/token/refresh/');
    return response.data;
  },

  logout: async (callApi = true) => {
    if (callApi) {
      try {
        await apiClient.post('/auth/logout/');
      } catch (err) {
        console.error('Logout API failed', err);
      }
    }
    localStorage.removeItem('user');
    window.location.href = '/login';
  },

  getCurrentUser: () => {
    const user = localStorage.getItem('user');
    return user ? JSON.parse(user) : null;
  },

  updateMe: async (data) => {
    const response = await apiClient.patch('/auth/me/', data);
    if (response.data) {
      localStorage.setItem('user', JSON.stringify(response.data));
    }
    return response.data;
  },

  getUsage: async () => {
    const response = await apiClient.get('/auth/organization/usage/');
    return response.data;
  },

  getOrganization: async () => {
    const response = await apiClient.get('/auth/organization/');
    return response.data;
  },

  updateOrganization: async (data) => {
    const response = await apiClient.patch('/auth/organization/', data);
    return response.data;
  },

  isAuthenticated: () => {
    return !!localStorage.getItem('user');
  },
};

export const CompetitorService = {
  list: (includeInactive = false) => apiClient.get(`/competitors/?include_inactive=${includeInactive}`).then(res => res.data),
  get: (id) => apiClient.get(`/competitors/${id}/`).then(res => res.data),
  create: (data) => apiClient.post('/competitors/', data).then(res => res.data),
  reactivate: (id) => apiClient.patch(`/competitors/${id}/`, { is_active: true }).then(res => res.data),
  delete: (id) => apiClient.delete(`/competitors/${id}/`),
  triggerAdScrape: (id) => apiClient.post(`/competitors/${id}/scrape-ads/`).then(res => res.data),
  discoverUrls: (id) => apiClient.post(`/competitors/${id}/discover-urls/`).then(res => res.data),
  bulkAddUrls: (id, urls) => apiClient.post(`/competitors/${id}/bulk-add-urls/`, { urls }).then(res => res.data),
};

export const MonitoredURLService = {
  list: (competitorId, includeInactive = false) => apiClient.get(`/competitors/${competitorId}/urls/?include_inactive=${includeInactive}`).then(res => res.data),
  create: (competitorId, data) => apiClient.post(`/competitors/${competitorId}/urls/`, data).then(res => res.data),
  reactivate: (competitorId, urlId) => apiClient.patch(`/competitors/${competitorId}/urls/${urlId}/`, { is_active: true }).then(res => res.data),
  delete: (competitorId, urlId) => apiClient.delete(`/competitors/${competitorId}/urls/${urlId}/`),
  triggerScrape: (competitorId, urlId) => apiClient.post(`/competitors/${competitorId}/urls/${urlId}/scrape/`),
};

export const SignalsService = {
  list: (params) => apiClient.get('/signals/', { params }).then(res => res.data),
  markRead: (id) => apiClient.post(`/signals/${id}/mark-read/`),
};

export const BattlecardService = {
  list: (params) => apiClient.get('/battlecards/', { params }).then(res => res.data),
  get: (id) => apiClient.get(`/battlecards/${id}/`).then(res => res.data),
  exportPdf: async (id) => {
    const response = await apiClient.get(`/battlecards/${id}/export_pdf/`, {
      responseType: 'blob',
    });
    return response.data;
  },
};

export const AdsService = {
  list: (params) => apiClient.get('/ads/', { params }).then(res => res.data),
  deleteAll: (competitorId) => apiClient.delete('/ads/delete_all/', { params: { competitor_id: competitorId } }).then(res => res.data),
};

export const NotificationService = {
  list: () => apiClient.get('/notifications/').then(res => res.data),
  update: (id, data) => apiClient.patch(`/notifications/${id}/`, data).then(res => res.data),
  test: (id) => apiClient.post(`/notifications/${id}/test/`).then(res => res.data),
  sendDigest: () => apiClient.post('/notifications/send-digest/').then(res => res.data),
};


export const WaitlistService = {
  join: async (data) => {
    const response = await apiClient.post('/waitlist/join/', data);
    return response.data;
  },
};

export const SearchService = {
  query: async (q) => {
    const response = await apiClient.get('/search/', { params: { q } });
    return response.data;
  }
};

export const ChatService = {
  listSessions: () => apiClient.get('/chat/sessions/').then(res => res.data),
  getSession: (id) => apiClient.get(`/chat/sessions/${id}/`).then(res => res.data),
  createSession: (data) => apiClient.post('/chat/sessions/', data).then(res => res.data),
  deleteSession: (id) => apiClient.delete(`/chat/sessions/${id}/`),
  sendMessage: (sessionId, content) => apiClient.post(`/chat/sessions/${sessionId}/messages/`, { content }).then(res => res.data),
};

export const AnalyticsService = {
  signalFrequency: (period = '30d') =>
    apiClient.get(`/analytics/signal-frequency/?period=${period}`).then(res => res.data),
  competitorActivity: (period = '30d') =>
    apiClient.get(`/analytics/competitor-activity/?period=${period}`).then(res => res.data),
  adTrajectory: (period = '30d') =>
    apiClient.get(`/analytics/ad-trajectory/?period=${period}`).then(res => res.data),
  pricingTimeline: (period = '30d') =>
    apiClient.get(`/analytics/pricing-timeline/?period=${period}`).then(res => res.data),
  marketPulse: (period = '30d') =>
    apiClient.get(`/analytics/market-pulse/?period=${period}`).then(res => res.data),
};

export const WinLossService = {
  list: (params) => apiClient.get('/win-loss/', { params }).then(res => res.data),
  create: (data) => apiClient.post('/win-loss/', data).then(res => res.data),
  update: (id, data) => apiClient.patch(`/win-loss/${id}/`, data).then(res => res.data),
  delete: (id) => apiClient.delete(`/win-loss/${id}/`),
  stats: (params) => apiClient.get('/win-loss/stats/', { params }).then(res => res.data),
  insights: (params) => apiClient.get('/win-loss/insights/', { params }).then(res => res.data),
  generateInsights: (data) => apiClient.post('/win-loss/generate-insights/', data).then(res => res.data),
};

export const RfpService = {
  analyze: (text) => apiClient.post('/rfp/analyze/', { text }).then(res => res.data),
  analyzeFile: (file) => {
    const fd = new FormData()
    fd.append('file', file)
    return apiClient.post('/rfp/analyze/', fd, {
      headers: { 'Content-Type': undefined },
    }).then(res => res.data)
  },
  history: () => apiClient.get('/rfp/').then(res => res.data),
};

export const PredictionService = {
  list: (params) => apiClient.get('/predictions/', { params }).then(res => res.data),
  update: (id, data) => apiClient.patch(`/predictions/${id}/`, data).then(res => res.data),
  generate: () => apiClient.post('/predictions/generate/').then(res => res.data),
};

export const SlackService = {
  getWorkspace: () => apiClient.get('/slack/workspace/').then(res => res.data),
  disconnectWorkspace: () => apiClient.delete('/slack/workspace/'),
  getInstallUrl: (redirect) => apiClient.get(`/slack/install/${redirect ? `?redirect=${redirect}` : ''}`).then(res => res.data),
  listSubscriptions: () => apiClient.get('/slack/subscriptions/').then(res => res.data),
  createSubscription: (data) => apiClient.post('/slack/subscriptions/', data).then(res => res.data),
  updateSubscription: (id, data) => apiClient.patch(`/slack/subscriptions/${id}/`, data).then(res => res.data),
  deleteSubscription: (id) => apiClient.delete(`/slack/subscriptions/${id}/`),
};

export default apiClient;
