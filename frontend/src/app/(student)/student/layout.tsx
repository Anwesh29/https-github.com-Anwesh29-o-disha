"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { NotificationBell } from "@/components/notifications/NotificationBell";
import { ThemeToggle } from "@/components/ui/theme-toggle";
import { logout } from "@/lib/auth";
import { Home, User, Award, Briefcase, FileText, LogOut, TrendingUp, BookOpen, MessageSquare, Newspaper, Menu, X } from "lucide-react";
import { cn } from "@/lib/utils";

const navItems = [
  { href: "/student/dashboard", label: "Dashboard", icon: Home, dataTour: undefined },
  { href: "/student/recommendations", label: "Career Paths", icon: TrendingUp, dataTour: undefined },
  { href: "/student/learning-path", label: "Learning Path", icon: BookOpen, dataTour: undefined },
  { href: "/student/interview", label: "Interview Prep", icon: MessageSquare, dataTour: "nav-interview" },
  { href: "/student/feed", label: "Industry Insights", icon: Newspaper, dataTour: undefined },
  { href: "/student/profile", label: "Profile", icon: User, dataTour: "nav-profile" },
  { href: "/student/skills", label: "Skills", icon: Award, dataTour: "nav-skills" },
  { href: "/student/projects", label: "Projects", icon: Briefcase, dataTour: "nav-projects" },
  { href: "/student/resume", label: "Resume", icon: FileText, dataTour: undefined },
];

export default function StudentLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const handleLogout = () => {
    logout();
  };

  return (
      <div className="min-h-screen bg-background">
        {/* Sidebar - Desktop */}
        <aside className="hidden md:flex fixed left-0 top-0 h-full w-64 border-r bg-card">
        <div className="flex flex-col h-full w-full">
          {/* Logo */}
          <div className="p-6 border-b">
            <h1 className="text-2xl font-bold">O-Disha</h1>
            <p className="text-sm text-muted-foreground">Student Portal</p>
          </div>

          {/* Navigation */}
          <nav className="flex-1 p-4 space-y-2">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    "flex items-center gap-3 px-4 py-3 rounded-lg transition-colors",
                    isActive
                      ? "bg-primary text-primary-foreground"
                      : "hover:bg-accent hover:text-accent-foreground"
                  )}
                  {...(item.dataTour ? { 'data-tour': item.dataTour } : {})}
                >
                  <Icon className="h-5 w-5" />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>

          {/* Logout */}
          <div className="p-4 border-t">
            <Button
              variant="ghost"
              className="w-full justify-start"
              onClick={handleLogout}
            >
              <LogOut className="h-5 w-5 mr-3" />
              Logout
            </Button>
          </div>
        </div>
      </aside>

      {/* Mobile Menu Overlay */}
      {mobileMenuOpen && (
        <div 
          className="md:hidden fixed inset-0 bg-background/80 backdrop-blur-sm z-40"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      {/* Sidebar - Mobile */}
      <aside className={cn(
        "md:hidden fixed left-0 top-0 h-full w-64 border-r bg-card z-50 transition-transform duration-300",
        mobileMenuOpen ? "translate-x-0" : "-translate-x-full"
      )}>
        <div className="flex flex-col h-full">
          {/* Logo */}
          <div className="p-6 border-b flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold">O-Disha</h1>
              <p className="text-sm text-muted-foreground">Student Portal</p>
            </div>
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setMobileMenuOpen(false)}
            >
              <X className="h-5 w-5" />
            </Button>
          </div>

          {/* Navigation */}
          <nav className="flex-1 p-4 space-y-2">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={() => setMobileMenuOpen(false)}
                  className={cn(
                    "flex items-center gap-3 px-4 py-3 rounded-lg transition-colors",
                    isActive
                      ? "bg-primary text-primary-foreground"
                      : "hover:bg-accent hover:text-accent-foreground"
                  )}
                  {...(item.dataTour ? { 'data-tour': item.dataTour } : {})}
                >
                  <Icon className="h-5 w-5" />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>

          {/* Logout */}
          <div className="p-4 border-t">
            <Button
              variant="ghost"
              className="w-full justify-start"
              onClick={handleLogout}
            >
              <LogOut className="h-5 w-5 mr-3" />
              Logout
            </Button>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <div className="md:ml-64">
        {/* Header with NotificationBell and ThemeToggle */}
        <header className="sticky top-0 z-30 border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
          <div className="flex h-16 items-center justify-between gap-2 px-4 md:px-8">
            {/* Mobile menu button */}
            <Button
              variant="ghost"
              size="icon"
              className="md:hidden"
              onClick={() => setMobileMenuOpen(true)}
            >
              <Menu className="h-5 w-5" />
              <span className="sr-only">Open menu</span>
            </Button>
            
            {/* Mobile logo */}
            <h1 className="md:hidden text-lg font-bold">O-Disha</h1>
            
            {/* Right side actions */}
            <div className="flex items-center gap-2">
              <ThemeToggle />
              <NotificationBell />
            </div>
          </div>
        </header>
        
        {/* Page content */}
        <main className="p-4 md:p-8">
          {children}
        </main>
      </div>
    </div>
  );
}

