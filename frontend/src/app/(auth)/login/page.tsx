"use client";

import { useState, useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import Link from "next/link";
import { User, Briefcase, Building } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { useToast } from "@/hooks/use-toast";
import { login } from "@/lib/auth";
import { useAuthStore } from "@/store/auth-store";
import { handleApiError } from "@/lib/api";

const loginSchema = z.object({
  email: z.string().email("Invalid email address"),
  password: z.string().min(1, "Password is required"),
  user_type: z.enum(["student", "employer", "university_admin"]),
});

type LoginFormValues = z.infer<typeof loginSchema>;

export default function LoginPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { toast } = useToast();
  const setUser = useAuthStore((state) => state.setUser);
  const [isLoading, setIsLoading] = useState(false);

  // Get user type, redirect URL, and reason from query parameters
  const userTypeParam = searchParams.get("type") as "student" | "employer" | "university_admin" | null;
  const redirectUrl = searchParams.get("redirect");
  const reason = searchParams.get("reason");

  // Show toast notification based on reason
  useEffect(() => {
    if (reason) {
      const messages = {
        session_expired: {
          title: "Session Expired",
          description: "Your session has expired. Please login again to continue.",
          variant: "destructive" as const,
        },
        forbidden: {
          title: "Wrong User Type",
          description: "You tried to access a page that doesn't match your account type. Please make sure to select the correct user type below (Student, Employer, or University Admin).",
          variant: "destructive" as const,
        },
        server_error: {
          title: "Server Error",
          description: "We encountered a server error. Please try logging in again.",
          variant: "destructive" as const,
        },
      };

      const message = messages[reason as keyof typeof messages];
      if (message) {
        toast(message);
      }
    }
  }, [reason, toast]);

  const form = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: "",
      password: "",
      user_type: userTypeParam || "student",
    },
  });

  // Watch the user_type field for dynamic messaging
  const selectedUserType = form.watch("user_type");

  async function onSubmit(values: LoginFormValues) {
    setIsLoading(true);
    try {
      const response = await login(values);
      setUser({
        id: response.user_id,
        email: values.email,
        first_name: "",
        last_name: "",
        user_type: response.user_type as "student" | "employer" | "university_admin",
      });
      
      toast({
        title: "Success",
        description: "Logged in successfully. Redirecting...",
      });
      
      // Determine redirect destination
      let destination: string;
      if (redirectUrl) {
        destination = redirectUrl;
      } else {
        // Navigate based on user type
        if (response.user_type === "student") {
          destination = "/student/dashboard";
        } else if (response.user_type === "employer") {
          destination = "/employer/dashboard";
        } else if (response.user_type === "university_admin") {
          destination = "/university/dashboard";
        } else {
          destination = "/";
        }
      }
      
      // Use hard redirect to ensure authentication state is properly initialized
      // This prevents issues with AuthGuard checking before tokens are ready
      window.location.href = destination;
    } catch (error) {
      toast({
        title: "Error",
        description: handleApiError(error),
        variant: "destructive",
      });
      setIsLoading(false);
    }
    // Don't set isLoading to false here since we're redirecting
  }

  // User type-specific messaging
  const getUserTypeMessage = () => {
    switch (selectedUserType) {
      case "student":
        return {
          icon: User,
          title: "Welcome back, Student!",
          description: "Sign in to access your career dashboard.",
        };
      case "employer":
        return {
          icon: Briefcase,
          title: "Welcome back, Recruiter!",
          description: "Sign in to find the best candidates.",
        };
      case "university_admin":
        return {
          icon: Building,
          title: "Welcome back, Placement Officer!",
          description: "Sign in to view analytics.",
        };
      default:
        return {
          icon: User,
          title: "Welcome Back",
          description: "Sign in to your account",
        };
    }
  };

  const userTypeMessage = getUserTypeMessage();
  const Icon = userTypeMessage.icon;

  // Determine signup link based on selected user type
  const getSignupLink = () => {
    switch (selectedUserType) {
      case "student":
        return "/signup";
      case "employer":
        return "/signup-employer";
      case "university_admin":
        return "/signup-university";
      default:
        return "/signup";
    }
  };

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center gap-3 mb-2">
          <div className="w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center">
            <Icon className="h-5 w-5 text-primary" />
          </div>
          <div>
            <CardTitle>{userTypeMessage.title}</CardTitle>
            <CardDescription>{userTypeMessage.description}</CardDescription>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
            <FormField
              control={form.control}
              name="email"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Email</FormLabel>
                  <FormControl>
                    <Input
                      type="email"
                      placeholder="you@example.com"
                      {...field}
                    />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="password"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Password</FormLabel>
                  <FormControl>
                    <Input type="password" placeholder="••••••••" {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="user_type"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className="text-base font-semibold">I am logging in as: *</FormLabel>
                  <FormControl>
                    <div className="flex flex-col gap-2">
                      <label className={`flex items-center gap-3 p-4 rounded-lg border-2 cursor-pointer transition-all ${
                        field.value === "student" 
                          ? "border-primary bg-primary/5 shadow-sm" 
                          : "border-border hover:border-primary/50 hover:bg-accent"
                      }`}>
                        <input
                          type="radio"
                          value="student"
                          checked={field.value === "student"}
                          onChange={() => field.onChange("student")}
                          className="w-5 h-5"
                        />
                        <span className="font-medium">Student</span>
                      </label>
                      <label className={`flex items-center gap-3 p-4 rounded-lg border-2 cursor-pointer transition-all ${
                        field.value === "employer" 
                          ? "border-primary bg-primary/5 shadow-sm" 
                          : "border-border hover:border-primary/50 hover:bg-accent"
                      }`}>
                        <input
                          type="radio"
                          value="employer"
                          checked={field.value === "employer"}
                          onChange={() => field.onChange("employer")}
                          className="w-5 h-5"
                        />
                        <span className="font-medium">Employer</span>
                      </label>
                      <label className={`flex items-center gap-3 p-4 rounded-lg border-2 cursor-pointer transition-all ${
                        field.value === "university_admin" 
                          ? "border-primary bg-primary/5 shadow-sm" 
                          : "border-border hover:border-primary/50 hover:bg-accent"
                      }`}>
                        <input
                          type="radio"
                          value="university_admin"
                          checked={field.value === "university_admin"}
                          onChange={() => field.onChange("university_admin")}
                          className="w-5 h-5"
                        />
                        <span className="font-medium">University Admin</span>
                      </label>
                    </div>
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <Button type="submit" className="w-full" disabled={isLoading}>
              {isLoading ? "Signing in..." : "Sign in"}
            </Button>

            <p className="text-center text-sm text-muted-foreground">
              Don&apos;t have an account?{" "}
              <Link
                href={getSignupLink()}
                className="text-primary hover:underline font-medium"
              >
                Sign up
              </Link>
            </p>
          </form>
        </Form>
      </CardContent>
    </Card>
  );
}

