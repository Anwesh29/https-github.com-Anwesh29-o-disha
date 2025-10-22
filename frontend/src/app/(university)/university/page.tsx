"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

export default function UniversityBasePage() {
  const router = useRouter();

  useEffect(() => {
    router.replace("/university/dashboard");
  }, [router]);

  return (
    <div className="flex items-center justify-center min-h-screen">
      <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
    </div>
  );
}

