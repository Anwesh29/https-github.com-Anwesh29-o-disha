"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { ThemeToggle } from "@/components/ui/theme-toggle";
import { logout } from "@/lib/auth";
import { 
  LayoutDashboard, 
  Users, 
  TrendingUp, 
  FileText, 
  Settings, 
  LogOut 
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useAuthStore } from "@/store/auth-store";

const navigationItems = [
  {
    name: "Dashboard",
    href: "/university/dashboard",
    icon: LayoutDashboard,
  },
  {
    name: "Departments",
    href: "/university/departments",
    icon: TrendingUp,
  },
  {
    name: "At-Risk Students",
    href: "/university/at-risk",
    icon: Users,
  },
  {
    name: "Reports",
    href: "/university/reports",
    icon: FileText,
  },
  {
    name: "Content",
    href: "/university/content",
    icon: FileText,
  },
  {
    name: "Settings",
    href: "/university/settings",
    icon: Settings,
  },
];

export default function UniversityLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const router = useRouter();
  const user = useAuthStore((state) => state.user);

  const handleLogout = () => {
    logout();
  };

  return (
      <div className="flex h-screen bg-background">
        {/* Sidebar - Desktop */}
        <aside className="hidden md:flex md:flex-col md:w-64 border-r bg-card">
        {/* Logo/College Name */}
        <div className="p-6 border-b">
          <h1 className="text-xl font-bold text-foreground">
            {user?.college_name || "University Admin"}
          </h1>
          <p className="text-sm text-muted-foreground mt-1">
            Analytics Dashboard
          </p>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-4 space-y-2">
          {navigationItems.map((item) => {
            const Icon = item.icon;
            const isActive = pathname === item.href || pathname?.startsWith(item.href + "/");
            
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors",
                  isActive
                    ? "bg-primary text-primary-foreground"
                    : "text-muted-foreground hover:bg-accent hover:text-accent-foreground"
                )}
              >
                <Icon className="h-5 w-5" />
                {item.name}
              </Link>
            );
          })}
        </nav>

        {/* Theme Toggle and Logout */}
        <div className="p-4 border-t space-y-2">
          <div className="flex items-center justify-center pb-2">
            <ThemeToggle />
          </div>
          <Button
            variant="ghost"
            className="w-full justify-start text-muted-foreground hover:text-destructive"
            onClick={handleLogout}
          >
            <LogOut className="h-5 w-5 mr-3" />
            Logout
          </Button>
        </div>
      </aside>

      {/* Mobile Navigation */}
      <div className="md:hidden fixed top-0 left-0 right-0 bg-card border-b z-10">
        <div className="flex items-center justify-between p-4">
          <h1 className="text-lg font-bold">
            {user?.college_name || "University"}
          </h1>
          <div className="flex items-center gap-2">
            <ThemeToggle />
            <Button variant="ghost" size="sm" onClick={handleLogout}>
              <LogOut className="h-5 w-5" />
            </Button>
          </div>
        </div>
        <nav className="flex overflow-x-auto px-4 pb-2">
          {navigationItems.map((item) => {
            const Icon = item.icon;
            const isActive = pathname === item.href || pathname?.startsWith(item.href + "/");
            
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "flex flex-col items-center gap-1 px-3 py-2 rounded-lg text-xs font-medium transition-colors whitespace-nowrap",
                  isActive
                    ? "bg-primary text-primary-foreground"
                    : "text-muted-foreground"
                )}
              >
                <Icon className="h-5 w-5" />
                <span>{item.name}</span>
              </Link>
            );
          })}
        </nav>
      </div>

      {/* Main Content */}
      <main className="flex-1 overflow-auto">
        <div className="container mx-auto p-6 md:p-8 max-w-7xl mt-24 md:mt-0">
          {children}
        </div>
      </main>
    </div>
  );
}

