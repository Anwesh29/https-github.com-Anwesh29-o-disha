/**
 * Socket.io client configuration and connection management.
 */
import { io, Socket } from 'socket.io-client';

// Singleton socket instance
let socket: Socket | null = null;

/**
 * Get JWT token from localStorage (consistent with auth.ts).
 */
const getToken = (): string | null => {
  if (typeof window === 'undefined') return null;
  return localStorage.getItem('token');
};

/**
 * Initialize Socket.io connection.
 * @returns Socket instance
 */
export const initializeSocket = (): Socket => {
  if (socket && socket.connected) {
    return socket;
  }

  const token = getToken();
  const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

  socket = io(apiUrl, {
    auth: {
      token: token ? `Bearer ${token}` : ''
    },
    transports: ['websocket', 'polling'],
    reconnection: true,
    reconnectionAttempts: 5,
    reconnectionDelay: 1000,
    timeout: 10000
  });

  // Event listeners for connection status
  socket.on('connect', () => {
    console.log('Socket.io connected:', socket?.id);
  });

  socket.on('disconnect', (reason) => {
    console.log('Socket.io disconnected:', reason);
  });

  socket.on('connect_error', (error) => {
    console.error('Socket.io connection error:', error.message);
  });

  socket.on('error', (error) => {
    console.error('Socket.io error:', error);
  });

  return socket;
};

/**
 * Disconnect Socket.io connection.
 */
export const disconnectSocket = (): void => {
  if (socket) {
    socket.disconnect();
    socket = null;
  }
};

/**
 * Get current socket instance.
 * @returns Current socket instance or null
 */
export const getSocket = (): Socket | null => {
  return socket;
};

/**
 * Check if socket is connected.
 * @returns True if socket is connected
 */
export const isSocketConnected = (): boolean => {
  return socket !== null && socket.connected;
};

