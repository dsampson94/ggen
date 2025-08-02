"""
VGirl Platform - Next.js Integration Guide
==========================================
Complete REST API reference for atomic operations
"""

API_STRUCTURE = """
🔌 RESTFUL API ENDPOINTS FOR NEXT.JS
====================================

BASE URL: http://localhost:8000/api/

AUTHENTICATION:
POST /auth/login/          - Get JWT token
POST /auth/register/       - Create new user account
GET  /whoami/             - Get current user info
POST /auth/refresh/        - Refresh JWT token

CHARACTER MANAGEMENT (Atomic Operations):
GET    /characters/                    - List all characters
POST   /characters/create/             - Create new character
GET    /characters/{id}/               - Get character details
PUT    /characters/{id}/update/        - Update character
DELETE /characters/{id}/delete/        - Delete character
GET    /characters/{id}/images/        - Get character images
POST   /characters/{id}/images/upload/ - Upload character image

AI GENERATION (Fire & Forget):
POST /generate/                 - Generate character image
POST /generate/video/           - Generate character video
POST /generate/image-to-video/  - Convert image to video
POST /generate/dance/           - Generate dance video
POST /generate/talking-head/    - Generate talking head
POST /face-swap/               - Face swap request

GENERATION MONITORING:
GET /queue/                    - Get generation queue status
GET /queue/{request_id}/       - Get specific request status

AI CHAT (Real-time + REST):
GET  /chat/sessions/           - List chat sessions
POST /chat/sessions/create/    - Create new chat session
GET  /chat/sessions/{id}/messages/ - Get chat history
POST /chat/sessions/{id}/send/     - Send message (REST fallback)

MARKETPLACE:
GET  /marketplace/                     - Browse content packs
POST /marketplace/packs/create/        - Create content pack
POST /marketplace/packs/{id}/purchase/ - Purchase pack
POST /marketplace/packs/{id}/review/   - Add review
GET  /my/purchases/                    - User's purchases
GET  /my/creator-stats/                - Creator analytics

SYSTEM INFO:
GET /styles/            - Available art styles
GET /video-settings/    - Video generation options
GET /servers/status/    - ComfyUI server status
"""

print(API_STRUCTURE)

NEXTJS_PATTERNS = """
🚀 NEXT.JS INTEGRATION PATTERNS
===============================

1. ATOMIC CHARACTER OPERATIONS
------------------------------
// Create character
const createCharacter = async (characterData) => {
  const response = await fetch('/api/characters/create/', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(characterData)
  });
  return response.json();
};

// Get character with images
const getCharacterWithImages = async (characterId) => {
  const [character, images] = await Promise.all([
    fetch(`/api/characters/${characterId}/`).then(r => r.json()),
    fetch(`/api/characters/${characterId}/images/`).then(r => r.json())
  ]);
  return { ...character, images };
};

2. AI GENERATION (Fire & Monitor)
--------------------------------
// Start generation
const generateImage = async (prompt, characterId) => {
  const response = await fetch('/api/generate/', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      character_id: characterId,
      prompt: prompt,
      style: 'anime',
      resolution: '512x512'
    })
  });
  const { request_id } = await response.json();
  return request_id;
};

// Monitor progress
const monitorGeneration = async (requestId) => {
  const response = await fetch(`/api/queue/${requestId}/`);
  return response.json();
};

3. REAL-TIME CHAT
-----------------
// WebSocket connection
const connectToChat = (sessionId) => {
  const ws = new WebSocket(`ws://localhost:8000/ws/chat/${sessionId}/`);
  
  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    if (data.type === 'chat_message') {
      // Update chat UI
      addMessageToChat(data.message);
    }
  };
  
  return ws;
};

// Send message via WebSocket
const sendMessage = (ws, message) => {
  ws.send(JSON.stringify({
    type: 'chat_message',
    message: message
  }));
};

4. MARKETPLACE OPERATIONS
-------------------------
// Browse marketplace with filters
const browseMarketplace = async (filters = {}) => {
  const params = new URLSearchParams(filters);
  const response = await fetch(`/api/marketplace/?${params}`);
  return response.json();
};

// Purchase content pack
const purchasePack = async (packId, paymentMethod) => {
  const response = await fetch(`/api/marketplace/packs/${packId}/purchase/`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ payment_method: paymentMethod })
  });
  return response.json();
};
"""

print(NEXTJS_PATTERNS)

NORA_STYLE_IMPLEMENTATION = """
🎨 NORA-STYLE ATOMIC PATTERNS
=============================

1. COMPONENT-LEVEL API HOOKS
----------------------------
// useCharacter.js
export const useCharacter = (characterId) => {
  const [character, setCharacter] = useState(null);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    fetchCharacter(characterId).then(setCharacter).finally(() => setLoading(false));
  }, [characterId]);
  
  const updateCharacter = async (updates) => {
    const updated = await updateCharacterAPI(characterId, updates);
    setCharacter(updated);
    return updated;
  };
  
  return { character, updateCharacter, loading };
};

// useGeneration.js
export const useGeneration = () => {
  const [requests, setRequests] = useState({});
  
  const startGeneration = async (type, params) => {
    const requestId = await generateContent(type, params);
    setRequests(prev => ({ ...prev, [requestId]: { status: 'pending' } }));
    
    // Start monitoring
    monitorProgress(requestId);
    return requestId;
  };
  
  return { requests, startGeneration };
};

2. REAL-TIME STATE MANAGEMENT
-----------------------------
// useChat.js
export const useChat = (sessionId) => {
  const [messages, setMessages] = useState([]);
  const [ws, setWs] = useState(null);
  
  useEffect(() => {
    const websocket = connectToChat(sessionId);
    websocket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'chat_message') {
        setMessages(prev => [...prev, data.message]);
      }
    };
    setWs(websocket);
    
    return () => websocket.close();
  }, [sessionId]);
  
  const sendMessage = (message) => {
    if (ws) {
      ws.send(JSON.stringify({ type: 'chat_message', message }));
    }
  };
  
  return { messages, sendMessage };
};

3. ATOMIC CRUD OPERATIONS
-------------------------
// api/characters.js
export const characterAPI = {
  list: () => fetch('/api/characters/').then(r => r.json()),
  create: (data) => apiPost('/api/characters/create/', data),
  get: (id) => fetch(`/api/characters/${id}/`).then(r => r.json()),
  update: (id, data) => apiPut(`/api/characters/${id}/update/`, data),
  delete: (id) => apiDelete(`/api/characters/${id}/delete/`),
  getImages: (id) => fetch(`/api/characters/${id}/images/`).then(r => r.json()),
  uploadImage: (id, file) => apiUpload(`/api/characters/${id}/images/upload/`, file)
};

4. GENERATION PIPELINE
----------------------
// api/generation.js
export const generationAPI = {
  image: (params) => apiPost('/api/generate/', params),
  video: (params) => apiPost('/api/generate/video/', params),
  faceSwap: (params) => apiPost('/api/face-swap/', params),
  status: (requestId) => fetch(`/api/queue/${requestId}/`).then(r => r.json()),
  queue: () => fetch('/api/queue/').then(r => r.json())
};

5. MARKETPLACE INTEGRATION
--------------------------
// api/marketplace.js
export const marketplaceAPI = {
  browse: (filters) => {
    const params = new URLSearchParams(filters);
    return fetch(`/api/marketplace/?${params}`).then(r => r.json());
  },
  createPack: (data) => apiPost('/api/marketplace/packs/create/', data),
  purchase: (packId, payment) => apiPost(`/api/marketplace/packs/${packId}/purchase/`, payment),
  review: (packId, review) => apiPost(`/api/marketplace/packs/${packId}/review/`, review),
  myPurchases: () => fetch('/api/my/purchases/').then(r => r.json()),
  creatorStats: () => fetch('/api/my/creator-stats/').then(r => r.json())
};
"""

print(NORA_STYLE_IMPLEMENTATION)
