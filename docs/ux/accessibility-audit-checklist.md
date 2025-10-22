# Accessibility Audit Checklist

This checklist ensures WCAG 2.1 AA compliance across all pages covering keyboard navigation, screen reader support, color contrast, and semantic HTML.

---

## 1. Keyboard Navigation (WCAG 2.1.1, 2.1.2)

- [ ] All interactive elements accessible via Tab key (buttons, links, form fields, cards)
- [ ] Logical tab order (left-to-right, top-to-bottom)
- [ ] Focus visible on all interactive elements (outline, ring, or custom indicator)
- [ ] Enter key activates buttons and links
- [ ] Escape key closes modals and dropdowns
- [ ] Arrow keys navigate within components (dropdowns, tabs, radio groups)
- [ ] No keyboard traps (focus can always escape modals with Escape or Tab)
- [ ] Skip to main content link for screen reader users
- [ ] Keyboard shortcuts documented (e.g., '/' for search)

---

## 2. Screen Reader Support (WCAG 1.3.1, 4.1.2)

- [ ] All images have descriptive alt text (or `alt=""` for decorative images)
- [ ] Form fields have associated labels (explicit `<label>` or `aria-label`)
- [ ] Buttons have descriptive text or `aria-label` (not just icons)
- [ ] ARIA landmarks used (`role="navigation"`, `role="main"`, `role="complementary"`)
- [ ] ARIA live regions for dynamic content (`aria-live="polite"` for notifications)
- [ ] ARIA labels for icon-only buttons (`aria-label="Close"`, `aria-label="Menu"`)
- [ ] ARIA expanded/collapsed states for accordions and dropdowns
- [ ] ARIA selected states for tabs and radio groups
- [ ] ARIA invalid and error messages for form validation
- [ ] Heading hierarchy is logical (h1 > h2 > h3, no skipped levels)

---

## 3. Color Contrast (WCAG 1.4.3, 1.4.6)

- [ ] Body text on background: ≥4.5:1 contrast ratio (AA level)
- [ ] Large text (18pt+) on background: ≥3:1 contrast ratio
- [ ] UI components (buttons, borders, icons): ≥3:1 contrast ratio
- [ ] Link text distinguishable from body text (color + underline or bold)
- [ ] Focus indicators have ≥3:1 contrast with background
- [ ] Error messages have ≥4.5:1 contrast
- [ ] Placeholder text has ≥4.5:1 contrast (or use labels instead)
- [ ] Dark mode colors also meet contrast requirements
- [ ] Test with WebAIM Contrast Checker or browser DevTools

---

## 4. Semantic HTML (WCAG 1.3.1)

- [ ] Proper heading hierarchy (h1 for page title, h2 for sections, h3 for subsections)
- [ ] Use `<nav>` for navigation menus
- [ ] Use `<main>` for main content area
- [ ] Use `<article>` for independent content (blog posts, job listings)
- [ ] Use `<section>` for thematic groupings
- [ ] Use `<button>` for actions, `<a>` for navigation
- [ ] Use `<ul>`/`<ol>` for lists
- [ ] Use `<table>` with `<thead>`, `<tbody>`, `<th>` for tabular data
- [ ] Use `<form>` with proper field associations

---

## 5. Forms & Inputs (WCAG 3.3.1, 3.3.2, 3.3.3)

- [ ] All form fields have visible labels (not just placeholders)
- [ ] Required fields indicated with asterisk and `aria-required="true"`
- [ ] Error messages associated with fields (`aria-describedby`)
- [ ] Error messages are descriptive ("Email is required" not "Invalid input")
- [ ] Success states indicated (checkmark icon, green border)
- [ ] Autocomplete attributes for common fields (name, email, phone)
- [ ] Input types appropriate (`type="email"`, `type="tel"`, `type="number"`)
- [ ] Field validation on blur (not just on submit)
- [ ] Clear error recovery instructions

---

## 6. Images & Media (WCAG 1.1.1, 1.4.5)

- [ ] All images have alt text describing content
- [ ] Decorative images have `alt=""` (empty alt)
- [ ] Complex images (charts, diagrams) have detailed descriptions or data tables
- [ ] Icons have `aria-label` or are paired with visible text
- [ ] Logo has alt text with company name
- [ ] No text in images (use HTML text for accessibility and SEO)

---

## 7. Interactive Components (WCAG 2.1.1, 4.1.2)

- [ ] Modals/dialogs trap focus (focus stays within modal)
- [ ] Modals have close button and Escape key support
- [ ] Dropdowns navigable with Arrow keys
- [ ] Tabs navigable with Arrow keys, activated with Enter
- [ ] Accordions have `aria-expanded` state
- [ ] Tooltips appear on hover and focus (not just hover)
- [ ] Loading states announced to screen readers (`aria-live`, `role="status"`)
- [ ] Infinite scroll has "Load More" button alternative

---

## 8. Mobile & Touch (WCAG 2.5.5)

- [ ] Touch targets minimum 44x44px (WCAG 2.5.5)
- [ ] Adequate spacing between touch targets (8px minimum)
- [ ] No hover-only interactions (provide tap alternative)
- [ ] Swipe gestures have button alternatives
- [ ] Pinch-to-zoom not disabled
- [ ] Orientation supported (portrait and landscape)

---

## 9. Testing Tools

### Automated

- **axe-core DevTools extension** - Browser extension for automated scanning
- **Lighthouse accessibility audit** - Built into Chrome DevTools
- **WAVE browser extension** - Visualizes accessibility issues

### Manual

- **Keyboard-only navigation** - Disconnect mouse, navigate with Tab/Enter/Escape
- **Screen reader testing** - NVDA (Windows), JAWS (Windows), VoiceOver (Mac/iOS)

### Contrast

- **WebAIM Contrast Checker** - Online tool for checking contrast ratios
- **Chrome DevTools contrast ratio** - Built-in contrast checker

### Mobile

- **Chrome DevTools device emulation** - Test responsive design
- **Real device testing** - Test on actual iPhone/Android devices

---

## 10. Remediation Priority

### Critical (Fix Immediately)

- Keyboard traps
- Missing alt text on informational images
- Insufficient contrast (below 4.5:1 for text)
- Form labels missing

### High (Fix Before Launch)

- Unclear focus indicators
- Missing ARIA labels on icon buttons
- Heading hierarchy issues
- Missing form error messages

### Medium (Fix in Iteration)

- Tooltip accessibility improvements
- Complex component keyboard navigation
- Improved screen reader announcements

### Low (Nice-to-Have)

- Enhanced screen reader announcements
- Additional keyboard shortcuts
- Advanced focus management

---

## Testing Procedure

### 1. Automated Scan

1. Install axe DevTools extension
2. Open each page in browser
3. Run axe scan
4. Document all violations
5. Fix critical issues first

### 2. Keyboard Testing

1. Disconnect mouse
2. Navigate entire application with keyboard only
3. Verify Tab order is logical
4. Verify all interactive elements are reachable
5. Verify Escape closes modals
6. Document any issues

### 3. Screen Reader Testing

1. Install NVDA (Windows) or enable VoiceOver (Mac)
2. Navigate application with screen reader
3. Verify all content is announced correctly
4. Verify landmarks are properly labeled
5. Verify form validation is announced
6. Document any issues

### 4. Contrast Testing

1. Use WebAIM Contrast Checker
2. Test all text/background combinations
3. Test all UI component color combinations
4. Ensure 4.5:1 for text, 3:1 for components
5. Test both light and dark modes

### 5. Mobile Testing

1. Open Chrome DevTools
2. Enable device emulation
3. Test at 375px, 768px, 1024px widths
4. Verify touch targets are at least 44x44px
5. Test on real devices if possible

---

## Reporting Template

### Issue Format

**Issue:** [Brief description]  
**Location:** [Page/component]  
**WCAG Criterion:** [e.g., 2.1.1 Keyboard]  
**Severity:** [Critical/High/Medium/Low]  
**How to Fix:** [Specific steps]  
**Screenshot:** [If applicable]

### Example

**Issue:** Submit button not keyboard accessible  
**Location:** Job application form  
**WCAG Criterion:** 2.1.1 Keyboard  
**Severity:** Critical  
**How to Fix:** Change `<div onClick>` to `<button>` element  
**Screenshot:** [Attached]

---

## Success Criteria

- [ ] 0 critical accessibility violations (axe-core scan)
- [ ] All pages keyboard navigable
- [ ] All images have alt text
- [ ] All forms have labels and error messages
- [ ] Color contrast meets WCAG 2.1 AA (4.5:1 for text, 3:1 for components)
- [ ] Screen reader can navigate entire application
- [ ] Touch targets meet 44x44px minimum
- [ ] Manual testing completed for all major user flows

---

This checklist provides a systematic approach to accessibility auditing and ensures WCAG 2.1 AA compliance across the O-Disha platform.

