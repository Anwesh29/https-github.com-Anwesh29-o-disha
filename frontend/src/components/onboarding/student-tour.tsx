'use client';

import { useState, useEffect } from 'react';
import Joyride, { Step, CallBackProps, STATUS, ACTIONS } from 'react-joyride';

interface StudentTourProps {
  onComplete?: () => void;
  onSkip?: () => void;
}

export function StudentTour({ onComplete, onSkip }: StudentTourProps) {
  const [runTour, setRunTour] = useState(false);

  useEffect(() => {
    // Check if tour has been completed
    const tourCompleted = localStorage.getItem('student-tour-completed');
    
    // Only show tour if not completed (allow manual restart from settings)
    if (!tourCompleted) {
      // Delay to ensure DOM is ready
      const timer = setTimeout(() => setRunTour(true), 1000);
      return () => clearTimeout(timer);
    }
  }, []);

  const steps: Step[] = [
    {
      target: 'body',
      content: "Welcome to O-Disha! Let's take a quick tour of the platform to help you get started.",
      placement: 'center',
      disableBeacon: true,
    },
    {
      target: '[data-tour="crs-card"]',
      content: "Your Career Readiness Score shows how prepared you are for placements. Click 'Why this score?' to see detailed breakdown and improvement suggestions.",
      placement: 'bottom',
    },
    {
      target: '[data-tour="predictive-analytics"]',
      content: "Get AI-powered predictions for your expected salary and placement probability based on your profile and skills.",
      placement: 'bottom',
    },
    {
      target: '[data-tour="interview-preparation"]',
      content: "Practice interviews with our AI-powered chatbot. Get personalized feedback to improve your performance and track your progress over time.",
      placement: 'bottom',
    },
    {
      target: '[data-tour="quick-actions"]',
      content: "Quick access to manage your profile, skills, projects, and resume. Keep everything up-to-date for better opportunities!",
      placement: 'top',
    },
    {
      target: '[data-tour="nav-skills"]',
      content: "Add your skills here. More skills = better job matches and more accurate CRS!",
      placement: 'right',
    },
    {
      target: '[data-tour="nav-projects"]',
      content: "Showcase your projects to stand out to employers. Include GitHub links and technologies used.",
      placement: 'right',
    },
    {
      target: '[data-tour="nav-interview"]',
      content: "Access the full interview preparation suite with practice sessions and performance analytics.",
      placement: 'right',
    },
    {
      target: '[data-tour="nav-profile"]',
      content: "Complete your profile to get better recommendations and job matches. Keep it up-to-date!",
      placement: 'right',
    },
    {
      target: 'body',
      content: "You're all set! Start exploring and building your career. Good luck! 🚀",
      placement: 'center',
    },
  ];

  const handleJoyrideCallback = (data: CallBackProps) => {
    const { status, action } = data;

    if (status === STATUS.FINISHED) {
      // Tour completed
      localStorage.setItem('student-tour-completed', 'true');
      setRunTour(false);
      onComplete?.();
    } else if (status === STATUS.SKIPPED || action === ACTIONS.CLOSE) {
      // Tour skipped
      localStorage.setItem('student-tour-completed', 'true');
      setRunTour(false);
      onSkip?.();
    }
  };

  return (
    <Joyride
      steps={steps}
      run={runTour}
      continuous
      showProgress
      showSkipButton
      callback={handleJoyrideCallback}
      styles={{
        options: {
          primaryColor: 'hsl(var(--primary))',
          zIndex: 10000,
        },
        tooltip: {
          borderRadius: '0.5rem',
        },
        buttonNext: {
          backgroundColor: 'hsl(var(--primary))',
          borderRadius: '0.375rem',
          padding: '0.5rem 1rem',
        },
        buttonBack: {
          color: 'hsl(var(--muted-foreground))',
          marginRight: '0.5rem',
        },
        buttonSkip: {
          color: 'hsl(var(--muted-foreground))',
        },
      }}
      locale={{
        back: 'Back',
        close: 'Close',
        last: 'Finish',
        next: 'Next',
        skip: 'Skip Tour',
      }}
    />
  );
}

/**
 * Usage:
 * Add data-tour attributes to elements you want to highlight:
 * - data-tour="crs-card" on CRS card component
 * - data-tour="predictive-analytics" on predictive analytics section
 * - data-tour="interview-preparation" on interview preparation section
 * - data-tour="quick-actions" on quick actions section
 * - data-tour="nav-skills" on skills navigation link
 * - data-tour="nav-projects" on projects navigation link
 * - data-tour="nav-interview" on interview navigation link
 * - data-tour="nav-profile" on profile navigation link
 * 
 * Include <StudentTour /> in the student dashboard page.
 */

