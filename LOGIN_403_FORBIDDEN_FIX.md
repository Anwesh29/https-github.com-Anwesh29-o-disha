# Login 403 Forbidden Error - Diagnosis & Fix

## Issue
After logging in as a student, users are being redirected to:
```
http://localhost:3000/login?reason=forbidden&redirect=%2Fstudent%2Fdashboard
```

This indicates a **403 Forbidden** error when trying to access the student dashboard.

## Root Cause
The 403 error occurs when there's a **user type mismatch** between:
1. The user type you selected during login (e.g., "Student")
2. The actual user type of your account in the database (e.g., "Employer")

### How This Happens
1. You register/create an account as one user type (e.g., Employer)
2. Later, you try to log in but accidentally select a different user type (e.g., Student)
3. Login succeeds (backend is in testing mode with relaxed validation)
4. When you try to access the student dashboard, the backend checks if your token has `user_type: "student"`
5. The backend's `get_current_student` dependency returns 403 with the error "User is not a student"

## Solution

### For Users
**Make sure to select the correct user type when logging in:**

1. If you registered as a **Student** → Select "Student" when logging in
2. If you registered as an **Employer** → Select "Employer" when logging in  
3. If you registered as a **University Admin** → Select "University Admin" when logging in

### Improved Error Handling (Implemented)

I've updated the code to provide better error messages and debugging:

1. **Enhanced Login Page Error Message**
   - Changed from generic "Access Denied" to "Wrong User Type"
   - Added clear instructions to select the correct user type

2. **Better Console Logging**
   - Added detailed 403 error logging in the browser console
   - Shows which API endpoint failed and why

3. **Automatic Token Cleanup**
   - On 403 errors, tokens are now automatically cleared
   - Forces re-authentication with the correct user type

## How to Diagnose

1. **Open Browser Developer Tools** (F12)
2. **Try to log in**
3. **Check the Console tab** for errors like:
   ```javascript
   403 Forbidden Error: {
     detail: "User is not a student",
     path: "/student/dashboard",
     url: "/api/students/me/profile",
     method: "get"
   }
   ```

4. **If you see "User is not a student"** → You need to log in as Student
5. **If you see "User is not an employer"** → You need to log in as Employer
6. **If you see "User is not a university_admin"** → You need to log in as University Admin

## Testing Steps

1. Go to login page
2. **Check which user type you actually registered as**
3. Enter your email and password
4. **Select the SAME user type you registered with**
5. Click "Sign in"
6. You should successfully access your dashboard

## Files Modified

1. **frontend/src/lib/api.ts**
   - Enhanced 403 error handling with detailed console logging
   - Added automatic token cleanup on 403 errors

2. **frontend/src/app/(auth)/login/page.tsx**
   - Updated error message from "Access Denied" to "Wrong User Type"
   - Added helpful instructions about selecting correct user type

## Additional Notes

- The backend is currently in "production testing mode" with relaxed security
- Password verification is disabled
- Auto-user creation is enabled
- These are **temporary** measures for testing and will be removed before production

## If Issue Persists

If you continue to see 403 errors even after selecting the correct user type:

1. **Clear browser localStorage:**
   ```javascript
   // Open browser console and run:
   localStorage.clear();
   ```

2. **Check the backend logs** for any database issues

3. **Verify your account exists:**
   - Check the database to confirm your account and its user_type
   - Make sure the email matches exactly

4. **Contact support** with the console error details

