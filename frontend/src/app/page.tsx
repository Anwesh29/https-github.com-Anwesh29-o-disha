import { HeroSection } from '@/components/home/HeroSection';
import { FeatureHighlights } from '@/components/home/FeatureHighlights';
import { UserTypeCTAs } from '@/components/home/UserTypeCTAs';
import { StatsSection } from '@/components/home/StatsSection';

export default function Home() {
  return (
    <main className="min-h-screen">
      {/* Hero Section with Logo, Headline, and Value Proposition */}
      <HeroSection />

      {/* Feature Highlights - Why Choose O-Disha */}
      <FeatureHighlights />

      {/* User Type CTAs - Login/Sign Up for Students, Employers, Universities */}
      <UserTypeCTAs />

      {/* Stats Section - Social Proof with Animated Counters */}
      <StatsSection />
    </main>
  );
}

