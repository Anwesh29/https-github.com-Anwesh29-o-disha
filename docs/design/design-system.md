# O-Disha Design System

## Overview

**Purpose:** Ensure visual consistency, improve development speed, and maintain brand identity across the O-Disha platform.

**Based on:** Tailwind CSS + Shadcn UI + Custom design tokens

**Accessibility:** WCAG 2.1 AA compliant (4.5:1 contrast for text, 3:1 for UI components)

---

## Color System

### Semantic Colors (CSS Variables)

All colors are defined as CSS variables in `frontend/src/app/globals.css` and support both light and dark themes.

| Color | Light Mode | Dark Mode | Usage |
|-------|------------|-----------|-------|
| **Primary** | `#3B82F6` (Blue) | `#60A5FA` (Lighter Blue) | CTAs, links, active states |
| **Secondary** | `#64748B` (Gray) | `#475569` (Dark Gray) | Secondary actions, muted elements |
| **Destructive** | `#EF4444` (Red) | `#DC2626` (Darker Red) | Errors, delete actions, warnings |
| **Success** | `#10B981` (Green) | `#059669` (Dark Green) | Success states, positive metrics |
| **Warning** | `#F59E0B` (Yellow) | `#D97706` (Orange) | Warnings, medium priority alerts |
| **Muted** | `#F1F5F9` (Light Gray) | `#1E293B` (Dark Gray) | Backgrounds, disabled states |

### Usage Guidelines

- **Primary:** Use for main CTAs ("Apply Now", "Submit", "Save")
- **Secondary:** Use for less important actions ("Cancel", "Back")
- **Destructive:** Use sparingly (delete, reject, critical errors)
- **Success:** Use for confirmations and positive feedback
- **Warning:** Use for cautionary messages and alerts

### Contrast Ratios

- Text on background: **7:1** (AAA level)
- UI components: **3:1** (AA level)
- All combinations tested and compliant with WCAG 2.1 AA standards

---

## Typography

### Font Family

**Inter** (sans-serif) - loaded via `next/font/google`

### Font Sizes

| Name | Size | Usage |
|------|------|-------|
| **Heading 1** | `text-4xl` (36px) | Page titles |
| **Heading 2** | `text-3xl` (30px) | Section titles |
| **Heading 3** | `text-2xl` (24px) | Card titles |
| **Heading 4** | `text-xl` (20px) | Subsection titles |
| **Body** | `text-base` (16px) | Default text |
| **Small** | `text-sm` (14px) | Secondary text, captions |
| **Tiny** | `text-xs` (12px) | Labels, badges |

### Font Weights

| Weight | Value | Usage |
|--------|-------|-------|
| **Regular** | 400 | Body text |
| **Medium** | 500 | Emphasized text |
| **Semibold** | 600 | Headings, buttons |
| **Bold** | 700 | Strong emphasis |

### Line Heights

| Type | Value | Usage |
|------|-------|-------|
| **Tight** | 1.25 | Headings |
| **Normal** | 1.5 | Body text |
| **Relaxed** | 1.75 | Long-form content |

---

## Spacing System

### Tailwind Spacing Scale

| Name | Size | Usage |
|------|------|-------|
| `0` | 0px | No spacing |
| `1` | 4px | Minimal spacing |
| `2` | 8px | Small spacing |
| `3` | 12px | Medium spacing |
| `4` | 16px | Default spacing |
| `6` | 24px | Large spacing |
| `8` | 32px | Extra large spacing |
| `12` | 48px | Section spacing |
| `16` | 64px | Page spacing |

### Component Spacing

- **Card padding:** `p-6` (24px)
- **Section spacing:** `space-y-8` (32px between sections)
- **Grid gaps:** `gap-4` (16px) for cards, `gap-2` (8px) for form fields
- **Button padding:** `px-4 py-2` (16px horizontal, 8px vertical)

### Layout Spacing

- **Page padding:** `p-4 md:p-6 lg:p-8` (responsive)
- **Container max-width:** `max-w-7xl` (1280px)
- **Section margins:** `mb-8` (32px between major sections)

---

## Component Patterns

### Cards

Use `Card` component with `CardHeader`, `CardContent`, `CardFooter` structure:

```tsx
<Card>
  <CardHeader>
    <CardTitle>Title</CardTitle>
    <CardDescription>Description</CardDescription>
  </CardHeader>
  <CardContent>
    {/* Content */}
  </CardContent>
  <CardFooter>
    {/* Footer actions */}
  </CardFooter>
</Card>
```

### Buttons

| Variant | Usage |
|---------|-------|
| **Primary** (default) | Main CTAs, submit actions |
| **Secondary** (outline) | Secondary actions, cancel buttons |
| **Destructive** | Delete, reject, critical actions |
| **Ghost** | Minimal emphasis, tertiary actions |

### Forms

Use `Form` component with `FormField`, `FormItem`, `FormLabel`, `FormControl`, `FormMessage` structure.

### Badges

Use `Badge` component with variant prop:
- `default` - Primary badges
- `secondary` - Secondary information
- `destructive` - Errors, critical status
- `success` - Success status
- `warning` - Warning status

### Loading States

Use `Skeleton` component matching component shapes:

```tsx
<Skeleton className="h-32 w-full" />
```

### Empty States

Use `EmptyState` component with icon, title, description, and action:

```tsx
<EmptyState
  icon={Briefcase}
  title="No jobs found"
  description="Try adjusting your filters"
  action={{ label: "Clear Filters", onClick: clearFilters }}
/>
```

### Error States

Use `ErrorState` component with retry functionality:

```tsx
<ErrorState
  error={error}
  title="Unable to load data"
  onRetry={refetch}
/>
```

---

## Interaction Patterns

### Hover Effects

- Cards: `hover:shadow-lg transition-shadow duration-200`
- Buttons: Handled by variant classes (automatic)
- Links: `hover:underline` or color change

### Active States

- Buttons: `active:scale-95` (subtle press feedback)
- Navigation items: Background color change with primary color

### Focus States

- All interactive elements: `focus-visible:outline-2 focus-visible:outline-ring`
- Focus visible for keyboard navigation (WCAG requirement)

### Disabled States

- Opacity: `disabled:opacity-50`
- Cursor: `disabled:cursor-not-allowed`

### Transitions

- Color transitions: `transition-colors duration-200`
- Layout transitions: `transition-all duration-300`

---

## Responsive Design

### Breakpoints

| Name | Size | Usage |
|------|------|-------|
| `sm` | 640px | Small tablets |
| `md` | 768px | Tablets |
| `lg` | 1024px | Small desktops |
| `xl` | 1280px | Large desktops |
| `2xl` | 1536px | Extra large screens |

### Mobile-First Approach

Base styles for mobile, use `md:` and `lg:` prefixes for larger screens:

```tsx
className="grid-cols-1 md:grid-cols-2 lg:grid-cols-4"
```

### Grid Patterns

- **Stats cards:** `grid-cols-1 md:grid-cols-2 lg:grid-cols-4`
- **Content cards:** `grid-cols-1 md:grid-cols-2 lg:grid-cols-3`
- **Form fields:** `grid-cols-1 md:grid-cols-2`

### Touch Targets

Minimum **44x44px** for all interactive elements (WCAG requirement)

---

## Accessibility Guidelines

### Keyboard Navigation

- All interactive elements accessible via Tab, Enter, Escape
- Logical tab order (left-to-right, top-to-bottom)
- Arrow keys for navigation within components

### Screen Readers

- Proper ARIA labels, roles, and live regions
- Semantic HTML (proper heading hierarchy)
- Descriptive alt text for images

### Focus Management

- Visible focus indicators on all interactive elements
- Logical tab order
- Focus trapping in modals

### Color Contrast

- Text: ≥4.5:1 ratio (AA level)
- UI components: ≥3:1 ratio
- Tested with WebAIM Contrast Checker

### Semantic HTML

- Use proper heading hierarchy (h1 > h2 > h3)
- Use `<nav>`, `<main>`, `<section>`, `<article>` appropriately
- Use `<button>` for actions, `<a>` for navigation

---

## Animation Guidelines

### Micro-interactions

- Hover effects: Subtle scale (1.02) or shadow changes
- Button press: Scale down (0.98) for tactile feedback
- Card animations: Fade in, slide in from bottom

### Page Transitions

- Fade in/out on navigation (0.2s duration)
- Smooth and subtle

### Loading Animations

- Shimmer effect for skeletons (2s infinite)
- Spinner for buttons and inline loading

### Stagger Animations

Cards animate in sequence (0.1s delay between each)

### Reduced Motion

Respect `prefers-reduced-motion` preference (disable animations for users with vestibular disorders)

---

## Usage Examples

### Creating a Card with Loading State

```tsx
{isLoading ? (
  <Skeleton className="h-32 w-full" />
) : (
  <Card>
    <CardHeader>
      <CardTitle>Title</CardTitle>
    </CardHeader>
    <CardContent>Content</CardContent>
  </Card>
)}
```

### Implementing a Form with Validation

```tsx
<Form>
  <FormField
    name="email"
    render={({ field }) => (
      <FormItem>
        <FormLabel>Email</FormLabel>
        <FormControl>
          <Input {...field} />
        </FormControl>
        <FormMessage />
      </FormItem>
    )}
  />
</Form>
```

### Adding Empty State to a List

```tsx
{items.length === 0 ? (
  <EmptyState
    icon={FileText}
    title="No items"
    description="Add your first item to get started"
    action={{ label: "Add Item", onClick: openDialog }}
  />
) : (
  <div>{items.map(item => <ItemCard key={item.id} item={item} />)}</div>
)}
```

---

This design system ensures consistency and provides clear guidelines for all developers working on the O-Disha frontend.

