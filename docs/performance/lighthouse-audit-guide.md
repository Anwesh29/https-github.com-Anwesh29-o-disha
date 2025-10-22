# Lighthouse Audit Guide

## Overview

This guide explains how to run Lighthouse audits to measure and optimize web performance for O-Disha. Lighthouse is Google's automated tool for auditing web performance, accessibility, SEO, and best practices.

**Target:** >90 performance score on all key pages

## Pages to Audit

1. **Student Dashboard:** `/student/dashboard`
2. **Job Listings:** `/student/jobs`
3. **Employer Dashboard:** `/employer/dashboard`
4. **University Dashboard:** `/university/dashboard`
5. **Landing Page:** `/`

## Running Lighthouse

### Method 1: Chrome DevTools

1. Open Chrome DevTools (F12 or right-click → Inspect)
2. Click the "Lighthouse" tab
3. Select categories: Performance, Accessibility, Best Practices, SEO
4. Select device: Desktop or Mobile
5. Click "Generate report"
6. Review results and recommendations

### Method 2: CLI

```bash
# Install Lighthouse globally
npm install -g lighthouse

# Run audit on specific page
lighthouse http://localhost:3000/student/dashboard --view

# Run audit on multiple pages
lighthouse http://localhost:3000/student/dashboard --output=html --output-path=./audits/dashboard.html
lighthouse http://localhost:3000/student/jobs --output=html --output-path=./audits/jobs.html
```

### Method 3: CI/CD (Automated)

The project includes automated Lighthouse audits in GitHub Actions. See `.github/workflows/performance-audit.yml`.

```bash
# Run in CI/CD
# Triggered on: push to main/develop, PRs to main, weekly schedule
```

## Performance Optimization Checklist

### 1. Reduce JavaScript Bundle Size

- [x] **Code splitting:** Next.js automatic route-based splitting
- [x] **Tree shaking:** Remove unused code
- [x] **Lazy load heavy components:** Charts (Recharts, D3.js), dialogs, modals
- [x] **Dynamic imports for below-the-fold content**
- **Target:** First Load JS <200KB

**Implementation:**
```typescript
// Lazy load chart components
const CRSTrendChart = dynamic(() => import("@/components/crs/CRSTrendChart"), {
  loading: () => <Skeleton />,
  ssr: false,
});
```

### 2. Optimize Images

- [x] **Use Next.js Image component** (automatic format optimization)
- [x] **Serve modern formats** (WebP, AVIF)
- [x] **Responsive images with srcset**
- [ ] **Lazy load images below the fold**
- [ ] **Use placeholder blur for better UX**
- **Target:** Largest Contentful Paint (LCP) <2.5s

**Implementation:**
```typescript
import Image from 'next/image';

<Image
  src="/logo.png"
  alt="Logo"
  width={200}
  height={50}
  priority={true}  // For above-the-fold images
  placeholder="blur"  // Smooth loading experience
/>
```

### 3. Minimize Render-Blocking Resources

- [x] **Inline critical CSS** (Next.js handles automatically)
- [x] **Defer non-critical JavaScript**
- [x] **Preload critical fonts**
- [x] **Remove unused CSS** (PurgeCSS via Tailwind)
- **Target:** First Contentful Paint (FCP) <1.8s

**Implementation:**
```typescript
// Optimized font loading
const inter = Inter({ 
  subsets: ['latin'], 
  display: 'swap',  // Fast text rendering
  preload: true,
});
```

### 4. Enable Compression

- [x] **Backend:** Gzip middleware in FastAPI (70-80% size reduction)
- [x] **Frontend:** Next.js built-in compression for static files
- [ ] **CDN:** Configure Cloudflare compression (Brotli)
- **Target:** 70-80% size reduction for text assets

### 5. Optimize API Responses

- [x] **Redis caching** (1h-24h TTL)
- [x] **Pagination for large result sets**
- [x] **Response compression** (gzip)
- [ ] **Minimize response payload** (exclude unnecessary fields)
- **Target:** API response time <500ms (cached: <100ms)

### 6. Reduce Layout Shift (CLS)

- [x] **Add skeleton loaders for async content**
- [ ] **Reserve space for images** (width/height attributes)
- [ ] **Avoid inserting content above existing content**
- **Target:** Cumulative Layout Shift (CLS) <0.1

**Implementation:**
```typescript
// Skeleton loader prevents layout shift
{isLoading ? (
  <Skeleton className="h-64 w-full" />
) : (
  <ChartComponent data={data} />
)}
```

### 7. Optimize Third-Party Scripts

- [ ] **Lazy load analytics scripts** (Google Analytics, Mixpanel)
- [ ] **Use Next.js Script component with strategy="lazyOnload"**
- [x] **Self-host fonts** (using next/font/google which optimizes)
- **Target:** Minimize third-party impact

**Implementation:**
```typescript
import Script from 'next/script';

<Script
  src="https://www.googletagmanager.com/gtag/js"
  strategy="lazyOnload"  // Load after page interactive
/>
```

## Expected Lighthouse Scores

| Metric | Target | Current |
|--------|--------|---------|
| **Performance** | >90 (goal: 95+) | TBD |
| **Accessibility** | >90 (goal: 95+) | TBD |
| **Best Practices** | >90 (goal: 95+) | TBD |
| **SEO** | >90 (goal: 95+) | TBD |

## Core Web Vitals

### Largest Contentful Paint (LCP)

**Target:** <2.5s

**Optimizations:**
- Lazy load below-the-fold images
- Optimize critical path CSS
- Use CDN for static assets
- Preload hero images with `priority`

### First Input Delay (FID)

**Target:** <100ms

**Optimizations:**
- Reduce JavaScript execution time
- Code split heavy libraries
- Defer non-critical scripts
- Use web workers for heavy computations

### Cumulative Layout Shift (CLS)

**Target:** <0.1

**Optimizations:**
- Specify image dimensions (width/height)
- Reserve space for dynamic content
- Use skeleton loaders
- Avoid inserting content above existing

## Common Issues and Fixes

### Issue: Large Bundle Size

**Symptoms:**
- First Load JS >200KB
- Slow initial page load
- Low Lighthouse performance score

**Fixes:**
1. Lazy load charts: `dynamic(() => import('./Chart'), { ssr: false })`
2. Use `optimizePackageImports` in next.config.js
3. Remove unused dependencies: `npm run depcheck`
4. Analyze bundle: `npm run analyze`

### Issue: Slow API Responses

**Symptoms:**
- API calls taking >1s
- Slow data loading
- Poor user experience

**Fixes:**
1. Verify caching is working (check Redis)
2. Add database indexes on filtered columns
3. Optimize queries (use eager loading, avoid N+1)
4. Increase database connection pool (prod: 20+30)

### Issue: Layout Shift

**Symptoms:**
- Content jumping during load
- CLS score >0.1
- Poor visual stability

**Fixes:**
1. Add skeleton loaders for async content
2. Specify image dimensions: `<Image width={} height={} />`
3. Avoid injecting content above existing content
4. Reserve space for dynamic content with min-height

### Issue: Render-Blocking Resources

**Symptoms:**
- Slow FCP/LCP
- "Eliminate render-blocking resources" warning
- Delayed content rendering

**Fixes:**
1. Inline critical CSS (Next.js does this automatically)
2. Defer JavaScript: `<Script strategy="lazyOnload" />`
3. Preload fonts: `<link rel="preload" as="font" />`
4. Remove unused CSS (Tailwind PurgeCSS)

## Monitoring

### Development

Run Lighthouse audits before each release:

```bash
# Run audit on key pages
npm run build
npm run start
lighthouse http://localhost:3000/student/dashboard --view
```

### CI/CD

Automated Lighthouse CI runs on:
- Every push to main/develop
- Every PR to main
- Weekly schedule (Monday 2 AM)

Results are:
- Commented on PRs
- Stored in GitHub Actions artifacts
- Fail build if performance <90

### Production

Use Lighthouse CI server or third-party monitoring:
- Track performance scores over time
- Set up alerts for score drops >5 points
- Monitor Core Web Vitals from real users
- Use Next.js Analytics for RUM (Real User Monitoring)

## Performance Budgets

Performance budgets enforce limits on bundle sizes and metrics:

```json
// lighthouserc.json
{
  "assert": {
    "assertions": {
      "categories:performance": ["error", {"minScore": 0.9}],
      "resource-summary:script:size": {"maxNumericValue": 200000},
      "resource-summary:stylesheet:size": {"maxNumericValue": 50000},
      "largest-contentful-paint": {"maxNumericValue": 2500},
      "cumulative-layout-shift": {"maxNumericValue": 0.1}
    }
  }
}
```

## Next Steps

1. **Run baseline audits** on all key pages
2. **Document current scores** in this guide
3. **Implement high-priority fixes** (lazy loading, compression, caching)
4. **Run audits again** to measure improvement
5. **Set up CI/CD monitoring** for continuous tracking
6. **Configure production monitoring** for real-user metrics

## Resources

- [Lighthouse Documentation](https://developer.chrome.com/docs/lighthouse/)
- [Core Web Vitals](https://web.dev/vitals/)
- [Next.js Performance](https://nextjs.org/docs/advanced-features/measuring-performance)
- [Lighthouse CI](https://github.com/GoogleChrome/lighthouse-ci)

