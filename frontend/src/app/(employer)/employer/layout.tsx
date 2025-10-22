"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { Button } from "@/components/ui/button"
import { NotificationBell } from "@/components/notifications/NotificationBell"
import { ThemeToggle } from "@/components/ui/theme-toggle"
import { Home, Briefcase, Users, Settings, LogOut, Search } from "lucide-react"
import { cn } from "@/lib/utils"
import { logout } from "@/lib/auth"
import { disconnectSocket } from "@/lib/socket"

const navItems = [
  { href: "/employer/dashboard", label: "Dashboard", icon: Home },
  { href: "/employer/jobs/new", label: "Post Job", icon: Briefcase },
  { href: "/employer/jobs", label: "My Jobs", icon: Briefcase },
  { href: "/employer/candidates", label: "Find Candidates", icon: Search },
  { href: "/employer/profile", label: "Profile", icon: Settings },
]

export default function EmployerLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname()

  const handleLogout = () => {
    // Disconnect socket before logout
    disconnectSocket()
    // Call centralized logout function
    logout()
  }

  return (
      <div className="flex min-h-screen">
        {/* Sidebar */}
        <aside className="hidden md:flex w-64 flex-col fixed inset-y-0 z-50 bg-gray-50 border-r">
        <div className="flex items-center h-16 px-6 border-b">
          <h1 className="text-xl font-bold text-primary">O-Disha</h1>
        </div>
        
        <nav className="flex-1 space-y-1 px-3 py-4">
          {navItems.map((item) => {
            const Icon = item.icon
            const isActive = pathname === item.href || pathname?.startsWith(item.href + "/")
            
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium transition-colors",
                  isActive
                    ? "bg-primary text-primary-foreground"
                    : "text-muted-foreground hover:bg-gray-100 hover:text-foreground"
                )}
              >
                <Icon className="h-5 w-5" />
                {item.label}
              </Link>
            )
          })}
        </nav>

        <div className="p-3 border-t">
          <Button
            variant="outline"
            className="w-full justify-start gap-3"
            onClick={handleLogout}
          >
            <LogOut className="h-5 w-5" />
            Logout
          </Button>
        </div>
      </aside>

      {/* Main content */}
      <div className="flex-1 md:pl-64">
        {/* Header with NotificationBell and ThemeToggle */}
        <header className="sticky top-0 z-40 border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
          <div className="flex h-16 items-center justify-end gap-2 px-6">
            <ThemeToggle />
            <NotificationBell />
          </div>
        </header>
        
        <main className="p-6">
          {children}
        </main>
      </div>
    </div>
  )
}

