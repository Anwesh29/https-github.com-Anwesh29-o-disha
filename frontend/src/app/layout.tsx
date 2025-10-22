import { Inter } from 'next/font/google';
import './globals.css';
import { Providers } from '@/components/providers';
import type { Metadata, Viewport } from 'next';

const inter = Inter({ 
  subsets: ['latin'], 
  variable: '--font-inter',
  display: 'swap', // Faster text rendering
  preload: true, // Preload critical font
});

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  maximumScale: 5,
  themeColor: '#0f172a',
};

export const metadata: Metadata = {
  title: 'O-Disha | AI-Powered Career Recommendation Platform',
  description: 'Empower Careers with AI — Smart Pathways for Every Student',
  keywords: ['career guidance', 'BPUT', 'placement', 'AI recommendations'],
  authors: [{ name: 'O-Disha Team' }],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={inter.variable} suppressHydrationWarning>
      <body className="min-h-screen bg-background font-sans antialiased">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}

