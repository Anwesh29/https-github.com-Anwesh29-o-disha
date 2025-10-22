/**
 * Custom React hook for Socket.io event handling.
 */
import { useEffect, useState, useCallback } from 'react';
import { getSocket } from '@/lib/socket';
import type { Socket } from 'socket.io-client';

/**
 * Hook to listen for Socket.io events.
 * Automatically manages event listener lifecycle.
 * 
 * @param eventName - Socket.io event name
 * @param callback - Callback function to handle event data
 * 
 * @example
 * useSocket('application_status_changed', (data) => {
 *   console.log('Status changed:', data);
 *   refetchApplications();
 * });
 */
export const useSocket = (eventName: string, callback: (data: any) => void): void => {
  const socket = getSocket();

  // Memoize callback to prevent unnecessary re-registrations
  const memoizedCallback = useCallback(callback, []);

  useEffect(() => {
    if (!socket) {
      console.warn('Socket not initialized. Call initializeSocket() first.');
      return;
    }

    // Register event listener
    socket.on(eventName, memoizedCallback);

    // Cleanup: Unregister event listener on unmount
    return () => {
      socket.off(eventName, memoizedCallback);
    };
  }, [socket, eventName, memoizedCallback]);
};

/**
 * Hook to listen for Socket.io events and store the latest data in state.
 * Useful for components that need to display the latest event data.
 * 
 * @param eventName - Socket.io event name
 * @returns Latest event data or null
 * 
 * @example
 * const newApplication = useSocketEvent<Application>('new_application_received');
 * if (newApplication) {
 *   console.log('New application received:', newApplication);
 * }
 */
export const useSocketEvent = <T = any>(eventName: string): T | null => {
  const [data, setData] = useState<T | null>(null);

  useSocket(eventName, (eventData: T) => {
    setData(eventData);
  });

  return data;
};

/**
 * Hook to get socket connection status.
 * Re-renders component when connection status changes.
 * 
 * @returns Socket connection status
 * 
 * @example
 * const isConnected = useSocketStatus();
 * return <div>{isConnected ? 'Connected' : 'Disconnected'}</div>;
 */
export const useSocketStatus = (): boolean => {
  const [isConnected, setIsConnected] = useState(false);
  const socket = getSocket();

  useEffect(() => {
    if (!socket) {
      setIsConnected(false);
      return;
    }

    setIsConnected(socket.connected);

    const handleConnect = () => setIsConnected(true);
    const handleDisconnect = () => setIsConnected(false);

    socket.on('connect', handleConnect);
    socket.on('disconnect', handleDisconnect);

    return () => {
      socket.off('connect', handleConnect);
      socket.off('disconnect', handleDisconnect);
    };
  }, [socket]);

  return isConnected;
};

