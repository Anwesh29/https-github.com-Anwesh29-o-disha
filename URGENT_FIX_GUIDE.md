# URGENT: Fix 403 Forbidden Redirect Loop

## The Problem
You're getting: `http://localhost:3000/login?reason=forbidden&redirect=%2Fstudent%2Fdashboard`

This means the JWT token has the wrong `user_type`.

## IMMEDIATE FIX STEPS

### Step 1: RESTART BACKEND SERVER

**THIS IS CRITICAL!** The code changes won't take effect until you restart.

#### On Windows PowerShell:
```powershell
# 1. Stop the current backend (Ctrl+C in the terminal running it)

# 2. Navigate to backend folder
cd backend

# 3. Activate virtual environment
.\venv\Scripts\activate

# 4. Restart the server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Or use your start script:
```powershell
cd backend
.\start_backend.ps1
```

### Step 2: Clear Browser Data

**In your browser (while on localhost:3000):**

1. Open DevTools (F12)
2. Go to **Console** tab
3. Run this command:
```javascript
localStorage.clear();
sessionStorage.clear();
location.reload();
```

### Step 3: Try Login Again

1. Go to `http://localhost:3000/login`
2. Select user type (e.g., "Student")
3. Enter email and password
4. Click "Sign in"

### Step 4: Watch the Logs

#### Backend Console (Terminal):
You should see:
```
[AUTH] Existing user found: email=test@example.com, user_type=student, user_id=xxx
[AUTH] Creating JWT token: user_id=xxx, user_type=student
[AUTH] Login successful. Returning user_type=student
```

#### Browser Console (F12):
You should see:
```
[AUTH] Login successful: { user_type: 'student', user_id: 'xxx' }
[AUTH] Tokens stored in localStorage
[AuthGuard] Checking authentication: { authenticated: true, hasToken: true }
[AuthGuard] Authenticated, allowing access
```

#### If Dashboard Makes API Call:
Backend should show:
```
[SECURITY] Token decoded - user_id: xxx, user_type: student, type: access
[DEPS] Token verified - user_id: xxx, user_type: student
[DEPS] get_current_student - Checking user_type: student
```

### Step 5: If Still Getting 403

Check backend console for:
```
[DEPS] 403 FORBIDDEN - User type is 'employer', expected 'student'
```

This tells you:
- **What the JWT has:** (e.g., 'employer')
- **What the endpoint expects:** (e.g., 'student')

## Common Issues & Fixes

### Issue 1: "Still shows old user_type in logs"
**Fix:** Backend server wasn't restarted
- Stop server completely (Ctrl+C)
- Restart it
- Clear browser localStorage

### Issue 2: "JWT has wrong user_type"
**Fix:** Old token is cached
```javascript
// In browser console:
localStorage.removeItem('token');
localStorage.removeItem('refresh_token');
location.href = '/login';
```

### Issue 3: "Backend changes not applying"
**Fix:** Make sure you saved all files
- Check `backend/routers/auth.py` has `final_user_type` variable
- Check `backend/core/deps.py` has the print statements
- Restart backend server

## Quick Test

Run this in browser console to check your current token:

```javascript
const token = localStorage.getItem('token');
if (token) {
  const payload = JSON.parse(atob(token.split('.')[1]));
  console.log('JWT Payload:', payload);
  console.log('User Type:', payload.user_type);
  console.log('User ID:', payload.sub);
} else {
  console.log('No token found');
}
```

This will show you what's actually in your JWT token.

## Expected Output

### Successful Login Flow:

1. **Backend login endpoint:**
   ```
   [AUTH] Existing user found: email=test@example.com, user_type=student, user_id=abc-123
   [AUTH] Creating JWT token: user_id=abc-123, user_type=student
   [AUTH] Login successful. Returning user_type=student
   ```

2. **Frontend receives:**
   ```
   [AUTH] Login successful: { user_type: 'student', user_id: 'abc-123' }
   [AUTH] Tokens stored in localStorage
   ```

3. **Frontend redirects:**
   - Goes to `/student/dashboard`

4. **Dashboard loads:**
   ```
   [AuthGuard] Checking authentication: { authenticated: true, hasToken: true }
   [AuthGuard] Authenticated, allowing access
   ```

5. **Dashboard makes API call to `/api/students/me/profile`:**
   ```
   [SECURITY] Token decoded - user_id: abc-123, user_type: student, type: access
   [DEPS] Token verified - user_id: abc-123, user_type: student
   [DEPS] get_current_student - Checking user_type: student
   ✅ Returns student data
   ```

6. **SUCCESS!** No redirect, dashboard stays loaded

## If Still Not Working

### Check these files have the changes:

1. **backend/routers/auth.py** - Line ~579 should have:
   ```python
   final_user_type = actual_user_type if actual_user_type else login_data.user_type
   ```

2. **backend/core/deps.py** - Should have print statements like:
   ```python
   print(f"[DEPS] get_current_student - Checking user_type: {current_user['user_type']}")
   ```

3. **backend/core/security.py** - Should have:
   ```python
   print(f"[SECURITY] Token decoded - user_id: {payload.get('sub')}, user_type: {payload.get('user_type')}, type: {payload.get('type')}")
   ```

### Nuclear Option (Complete Reset):

```powershell
# 1. Stop backend server (Ctrl+C)

# 2. Clear database (if using SQLite):
cd backend
del instance.db  # Or whatever your database file is

# 3. Restart backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 4. In browser console:
localStorage.clear();
sessionStorage.clear();

# 5. Go to http://localhost:3000
# 6. Sign up as new user
# 7. Should work!
```

## Contact Points

If still having issues, send me:
1. **Backend console output** (the full logs from login)
2. **Browser console output** (F12 → Console tab)
3. **JWT token payload** (run the "Quick Test" script above)

This will help me see exactly what's happening.

