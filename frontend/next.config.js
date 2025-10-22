/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  
  // Enable compression for static files (gzip)
  compress: true,
  
  // Production optimizations
  swcMinify: true, // Use SWC for faster minification (default in Next.js 14)
  poweredByHeader: false, // Remove X-Powered-By header for security
  generateEtags: true, // Enable ETags for caching
  
  // Image optimization
  images: {
    domains: ['localhost'],
    remotePatterns: [
      {
        protocol: 'https',
        hostname: '*.s3.*.amazonaws.com',
        pathname: '/odisha-resumes/**',
      },
      {
        protocol: 'https',
        hostname: '*.s3.amazonaws.com',
        pathname: '/**',
      },
      // CDN domain (conditionally added based on env)
      ...(process.env.CDN_ENABLED === 'true' && process.env.CDN_URL
        ? [{
            protocol: 'https',
            hostname: new URL(process.env.CDN_URL).hostname,
            pathname: '/**',
          }]
        : []),
    ],
    formats: ['image/avif', 'image/webp'], // Modern image formats
    deviceSizes: [640, 750, 828, 1080, 1200, 1920, 2048, 3840],
    imageSizes: [16, 32, 48, 64, 96, 128, 256, 384],
  },
  
  // CDN integration (Cloudflare)
  assetPrefix: process.env.CDN_ENABLED === 'true' ? process.env.CDN_URL : '',
  
  // API rewrites for development (proxy to backend)
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: 'http://localhost:8000/api/:path*',
      },
    ];
  },
  
  // Code splitting optimization (tree-shaking for common libraries)
  experimental: {
    optimizePackageImports: ['recharts', 'lucide-react', '@radix-ui/react-dialog'],
  },
  
  // Output configuration for Docker deployments
  output: 'standalone',
};

// Wrap with bundle analyzer (enabled when ANALYZE=true)
const withBundleAnalyzer = require('@next/bundle-analyzer')({
  enabled: process.env.ANALYZE === 'true',
});

module.exports = withBundleAnalyzer(nextConfig);

