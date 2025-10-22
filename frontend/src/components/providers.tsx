'use client';

import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useState, useEffect } from 'react';
import { ThemeProvider } from 'next-themes';
import { Toaster } from '@/components/ui/toaster';
import { initializeSocket, disconnectSocket } from '@/lib/socket';
import dynamic from 'next/dynamic';

// Lazy load React Query DevTools (only in development)
const ReactQueryDevtools = dynamic(
  () => import('@tanstack/react-query-devtools').then(mod => mod.ReactQueryDevtools),
  { ssr: false }
);

// Initialize axe for accessibility testing in development
if (typeof window !== 'undefined' && process.env.NODE_ENV === 'development') {
  import('@axe-core/react').then((axe) => {
    axe.default(require('react'), require('react-dom'), 1000);
  }).catch((err) => {
    console.error('Failed to load axe-core for accessibility testing:', err);
  });
}

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 60 * 1000, // 1 minute
            gcTime: 5 * 60 * 1000, // 5 minutes - keep unused data in cache longer (formerly cacheTime)
            refetchOnWindowFocus: false,
            retry: 1, // Reduce retry attempts (default is 3)
          },
        },
      })
  );

  // Initialize Socket.io connection for authenticated users
  useEffect(() => {
    // Check if user is authenticated (has token) - use consistent key 'token'
    const token = typeof window !== 'undefined' ? localStorage.getItem('token') : null;
    
    if (token) {
      // Initialize socket connection
      try {
        initializeSocket();
        console.log('Socket.io initialized');
      } catch (error) {
        console.error('Failed to initialize Socket.io:', error);
      }
    }

    // Cleanup on unmount
    return () => {
      disconnectSocket();
    };
  }, []);

  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider attribute="class" defaultTheme="system" enableSystem disableTransitionOnChange>
        {children}
        {process.env.NODE_ENV === 'development' && <ReactQueryDevtools initialIsOpen={false} />}
        <Toaster />
      </ThemeProvider>
    </QueryClientProvider>
  );
}

