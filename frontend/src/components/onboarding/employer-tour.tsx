'use client';

import { useState, useEffect } from 'react';
import Joyride, { Step, CallBackProps, STATUS, ACTIONS } from 'react-joyride';

interface EmployerTourProps {
  onComplete?: () => void;
  onSkip?: () => void;
}

export function EmployerTour({ onComplete, onSkip }: EmployerTourProps) {
  const [runTour, setRunTour] = useState(false);

  useEffect(() => {
    // Check if tour has been completed
    const tourCompleted = localStorage.getItem('employer-tour-completed');
    
    if (!tourCompleted) {
      const timer = setTimeout(() => setRunTour(true), 1000);
      return () => clearTimeout(timer);
    }
  }, []);

  const steps: Step[] = [
    {
      target: 'body',
      content: "Welcome to O-Disha! Let's explore how to find the best candidates for your company.",
      placement: 'center',
      disableBeacon: true,
    },
    {
      target: '[data-tour="dashboard-stats"]',
      content: "Your dashboard shows active job postings, total applications, and key metrics at a glance.",
      placement: 'bottom',
    },
    {
      target: '[data-tour="post-job"]',
      content: "Click here to post a new job. Our AI will automatically extract required skills from your description!",
      placement: 'bottom',
    },
    {
      target: '[data-tour="applications"]',
      content: "View all applications for your jobs, ranked by AI match scores. Higher scores mean better fit!",
      placement: 'bottom',
    },
    {
      target: '[data-tour="semantic-search"]',
      content: "Use natural language to find candidates: 'React developers with e-commerce experience'",
      placement: 'bottom',
    },
    {
      target: '[data-tour="pipeline"]',
      content: "Manage candidates through your hiring pipeline. Drag and drop to update application status!",
      placement: 'bottom',
    },
    {
      target: 'body',
      content: "You're all set! Start posting jobs to find great talent. Happy hiring! 🎯",
      placement: 'center',
    },
  ];

  const handleJoyrideCallback = (data: CallBackProps) => {
    const { status, action } = data;

    if (status === STATUS.FINISHED) {
      localStorage.setItem('employer-tour-completed', 'true');
      setRunTour(false);
      onComplete?.();
    } else if (status === STATUS.SKIPPED || action === ACTIONS.CLOSE) {
      localStorage.setItem('employer-tour-completed', 'true');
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
 * Add data-tour attributes to elements on the employer dashboard:
 * - data-tour="dashboard-stats" on dashboard stats cards section
 * - data-tour="post-job" on post job button
 * - data-tour="applications" on view applications button
 * - data-tour="semantic-search" on search candidates button
 * - data-tour="pipeline" on candidate pipeline button
 * 
 * All tour steps target elements that are always present on the dashboard.
 * Include <EmployerTour /> in the employer dashboard page.
 */

