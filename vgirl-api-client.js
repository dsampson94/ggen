// VGirl Platform API Client for Next.js
// Atomic RESTful operations following NORA patterns

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

// ============================================================================
// CORE API CLIENT
// ============================================================================

class VGirlAPIClient {
  constructor() {
    this.baseURL = API_BASE_URL;
    this.token = null;
  }

  setToken(token) {
    this.token = token;
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...(this.token && { Authorization: `Bearer ${this.token}` }),
        ...options.headers,
      },
      ...options,
    };

    if (config.body && typeof config.body === 'object') {
      config.body = JSON.stringify(config.body);
    }

    const response = await fetch(url, config);
    
    if (!response.ok) {
      const error = await response.json().catch(() => ({ message: 'Network error' }));
      throw new Error(error.message || `HTTP ${response.status}`);
    }

    return response.json();
  }

  // Convenience methods
  get(endpoint) { return this.request(endpoint, { method: 'GET' }); }
  post(endpoint, body) { return this.request(endpoint, { method: 'POST', body }); }
  put(endpoint, body) { return this.request(endpoint, { method: 'PUT', body }); }
  delete(endpoint) { return this.request(endpoint, { method: 'DELETE' }); }
}

// Global API client instance
const api = new VGirlAPIClient();

// ============================================================================
// AUTHENTICATION API
// ============================================================================

export const authAPI = {
  async login(username, password) {
    const response = await api.post('/auth/login/', { username, password });
    if (response.access) {
      api.setToken(response.access);
      localStorage.setItem('vgirl_token', response.access);
      localStorage.setItem('vgirl_refresh', response.refresh);
    }
    return response;
  },

  async register(userData) {
    return api.post('/auth/register/', userData);
  },

  async refresh() {
    const refreshToken = localStorage.getItem('vgirl_refresh');
    if (!refreshToken) throw new Error('No refresh token');
    
    const response = await api.post('/auth/refresh/', { refresh: refreshToken });
    if (response.access) {
      api.setToken(response.access);
      localStorage.setItem('vgirl_token', response.access);
    }
    return response;
  },

  async whoami() {
    return api.get('/whoami/');
  },

  logout() {
    api.setToken(null);
    localStorage.removeItem('vgirl_token');
    localStorage.removeItem('vgirl_refresh');
  }
};

// ============================================================================
// CHARACTER MANAGEMENT API (Atomic Operations)
// ============================================================================

export const characterAPI = {
  // Core CRUD operations
  async list(filters = {}) {
    const params = new URLSearchParams(filters).toString();
    return api.get(`/characters/${params ? `?${params}` : ''}`);
  },

  async create(characterData) {
    return api.post('/characters/create/', characterData);
  },

  async get(characterId) {
    return api.get(`/characters/${characterId}/`);
  },

  async update(characterId, updates) {
    return api.put(`/characters/${characterId}/update/`, updates);
  },

  async delete(characterId) {
    return api.delete(`/characters/${characterId}/delete/`);
  },

  // Image management
  async getImages(characterId) {
    return api.get(`/characters/${characterId}/images/`);
  },

  async uploadImage(characterId, imageFile, metadata = {}) {
    const formData = new FormData();
    formData.append('image', imageFile);
    Object.entries(metadata).forEach(([key, value]) => {
      formData.append(key, value);
    });

    return api.request(`/characters/${characterId}/images/upload/`, {
      method: 'POST',
      body: formData,
      headers: {} // Remove Content-Type to let browser set multipart boundary
    });
  },

  // Atomic operations
  async getWithImages(characterId) {
    const [character, images] = await Promise.all([
      this.get(characterId),
      this.getImages(characterId)
    ]);
    return { ...character, images };
  }
};

// ============================================================================
// AI GENERATION API (Fire & Monitor Pattern)
// ============================================================================

export const generationAPI = {
  // Start generation requests
  async generateImage(params) {
    return api.post('/generate/', params);
  },

  async generateVideo(params) {
    return api.post('/generate/video/', params);
  },

  async imageToVideo(params) {
    return api.post('/generate/image-to-video/', params);
  },

  async generateDance(params) {
    return api.post('/generate/dance/', params);
  },

  async generateTalkingHead(params) {
    return api.post('/generate/talking-head/', params);
  },

  async faceSwap(params) {
    return api.post('/face-swap/', params);
  },

  // Monitor generation progress
  async getStatus(requestId) {
    return api.get(`/queue/${requestId}/`);
  },

  async getQueue() {
    return api.get('/queue/');
  },

  // Utility method for polling
  async waitForCompletion(requestId, onProgress = null, timeout = 300000) {
    const startTime = Date.now();
    
    return new Promise((resolve, reject) => {
      const poll = async () => {
        try {
          const status = await this.getStatus(requestId);
          
          if (onProgress) onProgress(status);
          
          if (status.status === 'completed') {
            resolve(status);
          } else if (status.status === 'failed') {
            reject(new Error(status.error_message || 'Generation failed'));
          } else if (Date.now() - startTime > timeout) {
            reject(new Error('Generation timeout'));
          } else {
            setTimeout(poll, 2000); // Poll every 2 seconds
          }
        } catch (error) {
          reject(error);
        }
      };
      
      poll();
    });
  }
};

// ============================================================================
// CHAT API (REST + WebSocket)
// ============================================================================

export const chatAPI = {
  // Session management
  async listSessions() {
    return api.get('/chat/sessions/');
  },

  async createSession(characterId) {
    return api.post('/chat/sessions/create/', { character_id: characterId });
  },

  async getHistory(sessionId, limit = 50) {
    return api.get(`/chat/sessions/${sessionId}/messages/?limit=${limit}`);
  },

  // REST fallback for sending messages
  async sendMessage(sessionId, message) {
    return api.post(`/chat/sessions/${sessionId}/send/`, { message });
  },

  // WebSocket connection helper
  connectWebSocket(sessionId) {
    const wsURL = `ws://localhost:8000/ws/chat/${sessionId}/`;
    return new WebSocket(wsURL);
  }
};

// ============================================================================
// MARKETPLACE API
// ============================================================================

export const marketplaceAPI = {
  async browse(filters = {}) {
    const params = new URLSearchParams(filters).toString();
    return api.get(`/marketplace/${params ? `?${params}` : ''}`);
  },

  async createPack(packData) {
    return api.post('/marketplace/packs/create/', packData);
  },

  async purchase(packId, paymentData) {
    return api.post(`/marketplace/packs/${packId}/purchase/`, paymentData);
  },

  async review(packId, reviewData) {
    return api.post(`/marketplace/packs/${packId}/review/`, reviewData);
  },

  async getMyPurchases() {
    return api.get('/my/purchases/');
  },

  async getCreatorStats() {
    return api.get('/my/creator-stats/');
  },

  async getCreatorProfile(username) {
    return api.get(`/creators/${username}/`);
  }
};

// ============================================================================
// SYSTEM API
// ============================================================================

export const systemAPI = {
  async getStyles() {
    return api.get('/styles/');
  },

  async getVideoSettings() {
    return api.get('/video-settings/');
  },

  async getServerStatus() {
    return api.get('/servers/status/');
  }
};

// ============================================================================
// INITIALIZATION
// ============================================================================

// Auto-restore token on client initialization
if (typeof window !== 'undefined') {
  const storedToken = localStorage.getItem('vgirl_token');
  if (storedToken) {
    api.setToken(storedToken);
  }
}

// Export the configured API client
export { api as vgirlAPI };

// ============================================================================
// REACT HOOKS FOR ATOMIC OPERATIONS
// ============================================================================

export const useAuth = () => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const checkAuth = async () => {
      try {
        const userData = await authAPI.whoami();
        setUser(userData);
      } catch (error) {
        console.log('Not authenticated');
      } finally {
        setLoading(false);
      }
    };

    checkAuth();
  }, []);

  const login = async (username, password) => {
    const response = await authAPI.login(username, password);
    setUser(response.user);
    return response;
  };

  const logout = () => {
    authAPI.logout();
    setUser(null);
  };

  return { user, login, logout, loading };
};

export const useCharacter = (characterId) => {
  const [character, setCharacter] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (characterId) {
      characterAPI.getWithImages(characterId)
        .then(setCharacter)
        .catch(setError)
        .finally(() => setLoading(false));
    }
  }, [characterId]);

  const updateCharacter = async (updates) => {
    const updated = await characterAPI.update(characterId, updates);
    setCharacter(prev => ({ ...prev, ...updated }));
    return updated;
  };

  return { character, updateCharacter, loading, error };
};

export const useGeneration = () => {
  const [requests, setRequests] = useState({});

  const startGeneration = async (type, params) => {
    let response;
    
    switch (type) {
      case 'image':
        response = await generationAPI.generateImage(params);
        break;
      case 'video':
        response = await generationAPI.generateVideo(params);
        break;
      case 'face_swap':
        response = await generationAPI.faceSwap(params);
        break;
      default:
        throw new Error(`Unknown generation type: ${type}`);
    }

    const requestId = response.request_id;
    setRequests(prev => ({ 
      ...prev, 
      [requestId]: { status: 'pending', type, params } 
    }));

    // Start monitoring
    generationAPI.waitForCompletion(
      requestId,
      (status) => {
        setRequests(prev => ({ ...prev, [requestId]: status }));
      }
    ).catch(error => {
      setRequests(prev => ({ 
        ...prev, 
        [requestId]: { ...prev[requestId], status: 'failed', error: error.message } 
      }));
    });

    return requestId;
  };

  return { requests, startGeneration };
};

export const useChat = (sessionId) => {
  const [messages, setMessages] = useState([]);
  const [ws, setWs] = useState(null);
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    if (sessionId) {
      // Load chat history first
      chatAPI.getHistory(sessionId).then(history => {
        setMessages(history.messages || []);
      });

      // Connect WebSocket
      const websocket = chatAPI.connectWebSocket(sessionId);
      
      websocket.onopen = () => setConnected(true);
      websocket.onclose = () => setConnected(false);
      
      websocket.onmessage = (event) => {
        const data = JSON.parse(event.data);
        if (data.type === 'chat_message') {
          setMessages(prev => [...prev, data.message]);
        }
      };

      setWs(websocket);

      return () => {
        websocket.close();
        setConnected(false);
      };
    }
  }, [sessionId]);

  const sendMessage = (message) => {
    if (ws && connected) {
      ws.send(JSON.stringify({
        type: 'chat_message',
        message: message
      }));
    } else {
      // Fallback to REST API
      chatAPI.sendMessage(sessionId, message);
    }
  };

  return { messages, sendMessage, connected };
};
