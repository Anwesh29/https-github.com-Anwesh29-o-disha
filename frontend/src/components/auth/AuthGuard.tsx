"use client";

import { useEffect, useState } from "react";
import { useRouter, usePathname } from "next/navigation";
import { isAuthenticated } from "@/lib/auth";
import { Loader2 } from "lucide-react";

interface AuthGuardProps {
  children: React.ReactNode;
}

/**
 * AuthGuard component to protect authenticated routes
 * Checks if user is logged in and redirects to login page if not authenticated
 */
export function AuthGuard({ children }: AuthGuardProps) {
  const router = useRouter();
  const pathname = usePathname();
  const [isChecking, setIsChecking] = useState(true);

  useEffect(() => {
    // Check authentication status
    const checkAuth = () => {
      const authenticated = isAuthenticated();
      const token = localStorage.getItem('token');
      
      console.log('[AuthGuard] Checking authentication:', {
        pathname,
        authenticated,
        hasToken: !!token,
        tokenPreview: token ? token.substring(0, 20) + '...' : null
      });
      
      if (!authenticated) {
        console.log('[AuthGuard] Not authenticated, redirecting to login');
        // Derive user type from pathname
        const type = pathname.startsWith('/student') 
          ? 'student' 
          : pathname.startsWith('/employer') 
          ? 'employer' 
          : pathname.startsWith('/university') 
          ? 'university_admin' 
          : undefined;
        
        // Not authenticated - redirect to login with return URL and user type
        const redirectUrl = encodeURIComponent(pathname);
        const loginUrl = `/login?${type ? `type=${type}&` : ''}redirect=${redirectUrl}`;
        
        console.log('[AuthGuard] Redirecting to:', loginUrl);
        
        // Use hard redirect to ensure clean state
        window.location.href = loginUrl;
      } else {
        console.log('[AuthGuard] Authenticated, allowing access');
        // Authenticated - allow access
        setIsChecking(false);
      }
    };

    checkAuth();
  }, [pathname, router]);

  // Show loading spinner while checking authentication
  if (isChecking) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="text-center">
          <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4 text-primary" />
          <p className="text-sm text-muted-foreground">Checking authentication...</p>
        </div>
      </div>
    );
  }

  // Render protected content
  return <>{children}</>;
}

