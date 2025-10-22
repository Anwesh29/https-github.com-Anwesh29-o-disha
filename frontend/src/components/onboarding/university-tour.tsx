'use client';

import { useState, useEffect } from 'react';
import Joyride, { Step, CallBackProps, STATUS, ACTIONS } from 'react-joyride';

interface UniversityTourProps {
  onComplete?: () => void;
  onSkip?: () => void;
}

export function UniversityTour({ onComplete, onSkip }: UniversityTourProps) {
  const [runTour, setRunTour] = useState(false);

  useEffect(() => {
    // Check if tour has been completed
    const tourCompleted = localStorage.getItem('university-tour-completed');
    
    if (!tourCompleted) {
      const timer = setTimeout(() => setRunTour(true), 1000);
      return () => clearTimeout(timer);
    }
  }, []);

  const steps: Step[] = [
    {
      target: 'body',
      content: "Welcome to O-Disha Analytics! Let's explore your placement dashboard and data-driven insights.",
      placement: 'center',
      disableBeacon: true,
    },
    {
      target: '[data-tour="overview-metrics"]',
      content: "View key metrics: placement rate, average CTC, student distribution, and trends.",
      placement: 'bottom',
    },
    {
      target: '[data-tour="department-comparison"]',
      content: "Compare department performance to identify strengths and areas for improvement.",
      placement: 'bottom',
    },
    {
      target: '[data-tour="at-risk-students"]',
      content: "AI identifies students with <50% placement probability. View detailed intervention recommendations.",
      placement: 'bottom',
    },
    {
      target: '[data-tour="skill-gaps"]',
      content: "See which skills are missing across departments. Plan targeted training programs.",
      placement: 'bottom',
    },
    {
      target: '[data-tour="reports"]',
      content: "Generate PDF or Excel reports for management presentations and accreditation.",
      placement: 'bottom',
    },
    {
      target: '[data-tour="interventions"]',
      content: "Assign workshops and training to at-risk students. Track intervention effectiveness.",
      placement: 'bottom',
    },
    {
      target: 'body',
      content: "You're ready to use data-driven insights for better placements! Let's make a difference! 📊",
      placement: 'center',
    },
  ];

  const handleJoyrideCallback = (data: CallBackProps) => {
    const { status, action } = data;

    if (status === STATUS.FINISHED) {
      localStorage.setItem('university-tour-completed', 'true');
      setRunTour(false);
      onComplete?.();
    } else if (status === STATUS.SKIPPED || action === ACTIONS.CLOSE) {
      localStorage.setItem('university-tour-completed', 'true');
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
 * Add data-tour attributes to elements:
 * - data-tour="overview-metrics" on overview metrics section
 * - data-tour="department-comparison" on department comparison chart
 * - data-tour="at-risk-students" on at-risk students section
 * - data-tour="skill-gaps" on skill gap heatmap
 * - data-tour="reports" on reports button
 * - data-tour="interventions" on interventions section
 * 
 * Include <UniversityTour /> in the university dashboard page.
 */

