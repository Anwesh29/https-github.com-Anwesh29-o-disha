# O-Disha Frontend

Next.js 14 frontend application for the O-Disha platform, providing modern, responsive user interfaces for students, employers, and universities.

## Technology Stack

- **Framework:** Next.js 14 with App Router
- **UI Library:** React 18
- **Language:** TypeScript
- **Styling:** Tailwind CSS with Shadcn UI components
- **State Management:** React Query (server state), Zustand (client state)
- **Form Handling:** React Hook Form with Zod validation
- **HTTP Client:** Axios
- **Icons:** Lucide React
- **Charts:** Recharts (standard charts), D3.js (advanced visualizations)

## Features

### Student Portal
- Personalized dashboard with CRS score and career readiness
- Job search and application tracking
- AI-powered learning roadmap with skill recommendations
- Resume builder with multiple templates
- Interview preparation with mock interviews

### Employer Portal
- Job posting and management
- Candidate screening and shortlisting
- Application tracking and communication

### University Analytics Dashboard
- **Real-time Placement Metrics:** Track total students, placement rates, average CTC, and at-risk students
- **Department Performance Comparison:** Compare departments across placement rates, CTC, and student count
- **CRS Distribution Analysis:** Visualize student readiness across score ranges
- **At-Risk Student Identification:** ML-powered predictions with placement probability and intervention recommendations
- **Skill Gap Analysis:** Interactive D3.js heatmap showing department-wise skill coverage
- **Year-over-Year Trends:** Historical comparison and trend analysis
- **PDF and Excel Report Generation:** Export comprehensive reports for stakeholders
- **Bulk Actions:** Assign interventions, send notifications, and enroll students in workshops

### User Roles
- **Students:** Access personalized dashboards, job listings, and career development tools
- **Employers:** Manage job postings and review applications
- **University Admins:** Access analytics dashboard, track performance, and generate reports

## Prerequisites

- Node.js 18 or higher
- npm or yarn package manager

## Setup Instructions

### 1. Navigate to frontend directory

```bash
cd frontend
```

### 2. Install dependencies

```bash
npm install
# or
yarn install
```

### 3. Configure environment variables

```bash
cp .env.local.example .env.local
# Edit .env.local and configure the required variables
```

### 4. Ensure backend is running

Make sure the backend API is running at `http://localhost:8000`

### 5. Start development server

```bash
npm run dev
# or
yarn dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Development Commands

### Running Development Server

```bash
npm run dev     # Start with hot reload
```

### Building for Production

```bash
npm run build   # Create optimized production build
npm run start   # Start production server
```

### Code Quality

```bash
npm run lint          # Run ESLint
npm run type-check    # Run TypeScript type checking
npm run format        # Format code with Prettier
```

## Project Structure

```
frontend/
├── src/
│   ├── app/                    # Next.js App Router
│   │   ├── (auth)/            # Authentication route group
│   │   ├── (student)/         # Student route group
│   │   │   └── student/       # Student pages
│   │   │       ├── dashboard/     # Student dashboard
│   │   │       ├── jobs/          # Job listings
│   │   │       ├── learning-path/ # Learning roadmap
│   │   │       └── resume/        # Resume builder
│   │   ├── (employer)/        # Employer route group
│   │   │   └── employer/      # Employer pages
│   │   │       ├── dashboard/     # Employer dashboard
│   │   │       └── jobs/          # Job management
│   │   ├── (university)/      # University route group
│   │   │   └── university/    # University pages
│   │   │       ├── dashboard/     # Analytics overview
│   │   │       ├── departments/   # Department analytics & detail
│   │   │       ├── at-risk/       # At-risk students management
│   │   │       ├── reports/       # Report generation & export
│   │   │       └── settings/      # Admin profile settings
│   │   ├── layout.tsx         # Root layout
│   │   ├── page.tsx           # Home page
│   │   └── globals.css        # Global styles
│   ├── components/             # React components
│   │   ├── ui/                # Shadcn UI components
│   │   ├── student/           # Student-specific components
│   │   ├── employer/          # Employer-specific components
│   │   ├── university/        # University-specific components
│   │   │   ├── MetricsCard.tsx              # Reusable metrics display card
│   │   │   ├── SkillGapHeatmapChart.tsx     # D3.js heatmap for skill gaps
│   │   │   ├── CRSDistributionChart.tsx     # Histogram for CRS distribution
│   │   │   ├── DepartmentComparisonChart.tsx # Horizontal bar chart for departments
│   │   │   ├── YearOverYearTrendChart.tsx   # Multi-line chart for trends
│   │   │   ├── AtRiskStudentCard.tsx        # Card for at-risk student display
│   │   │   ├── BulkActionToolbar.tsx        # Toolbar for bulk student actions
│   │   │   ├── InterventionDialog.tsx       # Dialog for assigning interventions
│   │   │   └── ExportReportDialog.tsx       # Dialog for report export configuration
│   │   ├── shared/            # Shared components
│   │   └── providers.tsx      # Context providers
│   ├── lib/                    # Utility libraries
│   │   ├── api.ts             # API client configuration
│   │   ├── auth.ts            # Authentication utilities
│   │   └── utils.ts           # Utility functions
│   ├── store/                  # Zustand stores
│   │   └── auth-store.ts      # Authentication state
│   ├── hooks/                  # Custom React hooks
│   └── types/                  # TypeScript type definitions
├── public/                     # Static assets
├── next.config.js             # Next.js configuration
├── tailwind.config.ts         # Tailwind CSS configuration
├── tsconfig.json              # TypeScript configuration
├── .eslintrc.json             # ESLint configuration
├── .prettierrc                # Prettier configuration
└── package.json               # Dependencies and scripts
```

## Styling

### Tailwind CSS

The project uses Tailwind CSS for utility-first styling. All styles are configured in `tailwind.config.ts`.

### Shadcn UI

Shadcn UI provides accessible, customizable component primitives. Components are installed in `src/components/ui/`.

### CSS Variables

Theme colors are defined as CSS variables in `src/app/globals.css`, supporting both light and dark modes.

### Custom Utilities

The `cn()` utility function (from `src/lib/utils.ts`) intelligently merges Tailwind classes.

## State Management

### Server State (React Query)

Used for API data fetching, caching, and synchronization:
- Automatic background refetching
- Optimistic updates
- Request deduplication
- Pagination support

### Client State (Zustand)

Used for UI state and user preferences:
- Simple API
- No boilerplate
- TypeScript support
- Persistence with localStorage

### Local Storage

Used for:
- Authentication tokens
- User preferences
- Draft forms

## Code Quality

### TypeScript

Strict type checking is enabled for maximum type safety:
- All props and state must be typed
- No implicit `any` types
- Comprehensive type inference

### ESLint

Enforces code quality and consistency:
- Next.js recommended rules
- React best practices
- TypeScript-specific rules

### Prettier

Ensures consistent code formatting:
- Single quotes
- Semicolons
- 2-space indentation
- 100 character line width

## UI/UX Polish & Accessibility

The frontend implements comprehensive UI/UX enhancements and WCAG 2.1 AA accessibility compliance for an inclusive, polished user experience.

### Design System

- **Documentation:** See [Design System Guide](../docs/design/design-system.md)
- **Colors:** Semantic color system with CSS variables (primary, secondary, destructive, success, warning)
- **Typography:** Inter font, 7 size scales (text-xs to text-4xl), 4 weight levels (400-700)
- **Spacing:** Tailwind spacing scale (4px-64px), consistent component padding
- **Components:** 14 Shadcn UI base components + 30+ feature components
- **Enforcement:** ESLint rules, design system documentation, code review

### Dark Mode

- **Provider:** next-themes with SSR-safe hydration
- **Themes:** Light, Dark, System (respects OS preference)
- **Toggle:** ThemeToggle component in all layout headers
- **Implementation:** CSS variables with `.dark` class variants
- **Persistence:** Theme preference saved to localStorage

### Accessibility (WCAG 2.1 AA)

- **Keyboard Navigation:** Tab, Enter, Escape, Arrow keys for all interactions
- **Screen Readers:** ARIA labels, roles, live regions, semantic HTML
- **Color Contrast:** Text ≥4.5:1, UI components ≥3:1 (tested with WebAIM Contrast Checker)
- **Focus Management:** Visible focus indicators, focus trapping in modals (focus-trap-react)
- **Alt Text:** All images have descriptive alt text
- **Testing:** ESLint jsx-a11y plugin, axe-core DevTools, Lighthouse accessibility audit
- **Checklist:** See [Accessibility Audit Checklist](../docs/ux/accessibility-audit-checklist.md)

### Animations

- **Library:** framer-motion for complex animations, Tailwind transitions for simple effects
- **Micro-interactions:** Hover effects (scale, shadow), button press feedback (scale-95), card animations (fade-in, slide-in)
- **Page transitions:** Fade in/out on navigation (0.2s duration)
- **Loading animations:** Shimmer effect for skeletons (2s infinite)
- **Stagger animations:** Cards animate in sequence (0.1s delay between each)
- **Reduced motion:** Respects prefers-reduced-motion (disables animations for accessibility)

### Loading States

- **Skeleton component:** Consistent loading skeletons matching component shapes
- **Usage:** Replace all loading spinners with Skeleton components
- **Pattern:** `<Skeleton className="h-32 w-full" />` matches card height
- **Shimmer effect:** Animated gradient indicates active loading

### Empty States

- **EmptyState component:** Reusable with icon, title, description, CTA button
- **Usage:** All list views (jobs, applications, projects, skills, certifications)
- **Pattern:** Guide users to next action ("Add your first skill", "Browse jobs")
- **Examples:** No jobs found, no applications yet, no projects added

### Error States

- **ErrorState component:** Reusable with error message and retry functionality
- **Usage:** All API error scenarios
- **Pattern:** User-friendly messages in production, technical details in development
- **Retry:** Provides retry button for transient errors

### Onboarding Tours

- **Library:** react-joyride for guided tours
- **Tours:** 3 separate tours (student 8-10 steps, employer 6-8 steps, university admin 6-8 steps)
- **Triggers:** Auto-start for new users (created_at < 7 days ago), manual restart from settings
- **Features:** Skip button, progress indicator (step X of Y), keyboard navigation
- **Persistence:** Completion tracked in localStorage (prevents repeat tours)
- **Components:** StudentTour, EmployerTour, UniversityTour in `components/onboarding/`

### Usability Testing

- **Protocol:** Moderated sessions with 5+ users (2 students, 1 employer, 1 placement officer, 1 developer)
- **Methodology:** Task-based testing with think-aloud protocol
- **Metrics:** Task completion rate (>80%), SUS score (>68), time on task
- **Iteration:** Fix critical issues, retest, continuous improvement
- **Documentation:** See [Usability Testing Protocol](../docs/ux/usability-testing-protocol.md)

### Mobile Optimization

- **Testing:** Chrome DevTools device emulation, real device testing (iPhone, Android)
- **Touch targets:** Minimum 44x44px (WCAG 2.5.5 requirement)
- **Responsive design:** Mobile-first approach with Tailwind responsive utilities
- **Gestures:** Swipe, drag-and-drop with button alternatives for accessibility
- **Performance:** Lighthouse mobile score >90
- **Guide:** See [Mobile Optimization Guide](../docs/ux/mobile-optimization-guide.md)

### Component Library

**Base UI Components (18):**
- Button, Card, Input, Form, Dialog, Tabs, Progress, Badge, Accordion, Toast, Select, Textarea, Label, Popover, Skeleton, EmptyState, ErrorState, ThemeToggle

**Feature Components (30+):**
- CRSCard, JobCard, ApplicationCard, ProjectCard, SkillCard, CertificationCard, RecommendationCard, etc.

**Patterns:** Consistent structure, styling, and behavior across all components

### Development Guidelines

- **Design system:** Follow [Design System Guide](../docs/design/design-system.md) for all UI decisions
- **Accessibility:** Run `npm run lint` to catch a11y issues, test with keyboard and screen reader
- **Mobile:** Test all pages on mobile devices, ensure touch targets are adequate
- **Animations:** Use framer-motion for complex, Tailwind for simple, respect reduced motion
- **States:** Always provide loading, empty, and error states for all data fetching

### Development Commands

```bash
npm run dev          # Start development server with hot reload
npm run build        # Production build with optimizations
npm run lint         # Run ESLint with accessibility checks
npm run type-check   # TypeScript type checking
```

### Accessibility Testing

**Automated:**
- `npm run lint` (jsx-a11y plugin)
- axe-core DevTools extension
- Lighthouse accessibility audit

**Manual:**
- Keyboard-only navigation
- Screen reader testing (NVDA, JAWS, VoiceOver)
- WebAIM Contrast Checker
- WAVE browser extension

## Performance Optimization

The frontend is optimized for production deployment with comprehensive optimizations targeting Lighthouse scores >90.

### Code Splitting

- **Automatic:** Route-based splitting (each page is separate bundle)
- **Manual:** Lazy load heavy components (charts, dialogs, rich text editors)
- **Pattern:** `const Chart = dynamic(() => import('./Chart'), { loading: () => <Skeleton />, ssr: false })`
- **Benefits:** Reduces initial bundle by 30-50%, faster page loads

### Image Optimization

- **Next.js Image component:** Automatic format optimization (WebP, AVIF), responsive images, lazy loading
- **Best practices:** Always specify width/height, use priority for above-fold images, optimize source images
- **Configuration:** Configured in next.config.js with S3 domains and remote patterns

### Bundle Optimization

- **Analyze:** Run `npm run analyze` to visualize bundle sizes
- **Tree shaking:** Use named imports, configure optimizePackageImports in next.config.js
- **Remove unused:** Audit dependencies with depcheck, remove unused packages
- **Target:** First Load JS <200KB, Total Bundle <500KB

### Caching

- **React Query:** staleTime=60s, cacheTime=5min for optimal balance
- **API responses:** Backend caches with Redis (1h-24h TTL)
- **Static assets:** Next.js caches _next/static/* for 1 year (immutable)
- **CDN:** Cloudflare caches static assets globally (configured in next.config.js)

### Performance Targets

- **Lighthouse Performance:** >90 (target: 95+)
- **First Contentful Paint (FCP):** <1.8s
- **Largest Contentful Paint (LCP):** <2.5s
- **First Input Delay (FID):** <100ms
- **Cumulative Layout Shift (CLS):** <0.1
- **Time to Interactive (TTI):** <3.8s

### Monitoring

- Run Lighthouse audits weekly
- Track Core Web Vitals in production
- Use Next.js Analytics for real-user monitoring
- Set up alerts for performance regressions

### Development Commands

```bash
npm run analyze        # Analyze bundle sizes
npm run build          # Production build with optimizations
lighthouse http://localhost:3000 --view  # Run Lighthouse audit
```

**See also:**
- [Lighthouse Audit Guide](../docs/performance/lighthouse-audit-guide.md)
- [Frontend Optimization Guide](../docs/performance/frontend-optimization-guide.md)
- [CDN Integration Guide](../docs/performance/cdn-integration-guide.md)

## API Integration

The API client is configured in `src/lib/api.ts`:
- Automatic JWT token attachment
- Request/response interceptors
- Error handling
- Type-safe responses

Example usage:
```typescript
import { api } from '@/lib/api';

const response = await api.get('/api/students/profile');
const profile = response.data;
```

## Environment Variables

See `.env.local.example` for all required environment variables.

**Important:** Variables prefixed with `NEXT_PUBLIC_` are exposed to the browser. Never include sensitive keys in these variables.

## Contributing

Please read the root [CONTRIBUTING.md](../CONTRIBUTING.md) for guidelines on contributing to the frontend application.

