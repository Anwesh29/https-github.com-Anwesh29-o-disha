# Redis Caching Consistency Fix - Double-Encoding Resolution

## Summary
Fixed double-encoding issue in Redis caching for the recommendations router by ensuring cache writes and reads use consistent serialization paths.

## Problem Description

### Root Cause
The recommendations router was experiencing a **double-encoding** issue:

1. **Cache Write Path**: Router called `json.dumps(response.model_dump())` to pre-serialize data before passing to `RedisClient.set()`
2. **RedisClient.set()**: Already calls `json.dumps(value)` internally (line 62 in redis_client.py)
3. **Result**: Double-encoding - JSON string stored as JSON string

This caused cache misses because:
- `RedisClient.get()` deserializes once, returning a plain string instead of a Python dict
- Router attempted to construct Pydantic models from the string, which failed
- Errors were caught and logged as warnings, bypassing cache

### Impact
- Cache misses on every request despite data being cached
- Performance degradation due to repeated computations
- Inconsistent caching behavior across different routers

## Changes Implemented

### File: `backend/routers/recommendations.py`

#### 1. Fixed `get_career_recommendations()` (Line 170)
**Before:**
```python
await redis_client.set(
    cache_key,
    json.dumps(response.model_dump()),
    ttl=cache_ttl
)
```

**After:**
```python
await redis_client.set(
    cache_key,
    response.model_dump(mode='json'),
    ttl=cache_ttl
)
```

#### 2. Fixed `analyze_skill_gaps()` (Line 271)
**Before:**
```python
await redis_client.set(
    cache_key,
    json.dumps(response.model_dump()),
    ttl=cache_ttl
)
```

**After:**
```python
await redis_client.set(
    cache_key,
    response.model_dump(mode='json'),
    ttl=cache_ttl
)
```

#### 3. Fixed `generate_learning_roadmap()` (Line 391)
**Before:**
```python
await redis_client.set(
    cache_key,
    json.dumps(response.model_dump()),
    ttl=cache_ttl
)
```

**After:**
```python
await redis_client.set(
    cache_key,
    response.model_dump(mode='json'),
    ttl=cache_ttl
)
```

#### 4. Removed Unused Import
Removed `import json` (was line 38) as it's no longer needed after removing all `json.dumps()` calls.

## Serialization Contract

### Consistent Pattern Across All Routers
- **Cache Write**: Pass Python dict/object to `RedisClient.set()` using `response.model_dump(mode='json')`
- **Cache Read**: Treat `RedisClient.get()` result as deserialized Python object (dict)
- **NO manual json.dumps()/json.loads()** in routers

### Example Pattern (Content Router - Already Correct)
```python
# Write
await redis_client.set(cache_key, response.model_dump(mode='json'), ttl=3600)

# Read
cached_data = await redis_client.get(cache_key)
if cached_data:
    return ResponseModel(**cached_data)  # Direct use, no json.loads()
```

## Verification Steps

### Expected Behavior After Fix
1. **First Request**: 
   - Cache miss logged
   - Data computed and cached
   - Response returned

2. **Second Request (within TTL)**:
   - Cache hit logged
   - Cached data successfully deserialized
   - Response returned with `cached=True` flag (where applicable)
   - No warnings about parsing errors

### Monitoring Recommendations
Consider adding cache hit/miss counters in production:
```python
# On cache hit
await redis_client.increment_hit_counter('recommendations')

# On cache miss
await redis_client.increment_miss_counter('recommendations')
```

This aligns with existing patterns in `RedisClient` (lines 173-207 in redis_client.py).

## Related Files
- `backend/routers/recommendations.py` - Fixed (3 locations)
- `backend/services/redis_client.py` - Unchanged (correct implementation)
- `backend/routers/content.py` - Already using correct pattern (reference)

## Testing Checklist
- [x] No linter errors introduced
- [x] Removed unused `json` import
- [x] All three cache write locations updated
- [x] Consistent with content router pattern
- [ ] Manual testing: First request shows cache miss
- [ ] Manual testing: Second request shows cache hit
- [ ] Manual testing: No parsing error warnings in logs
- [ ] Manual testing: `cached` flag set correctly

## Bigger Picture
This fix ensures **uniform serialization contracts** across all routers:
- Prevents mixing manual JSON operations in routers
- Reduces subtle cache bugs from serialization drift
- Improves cache hit rates and overall performance
- Maintains consistency with other fixed routers (jobs, content, matching, etc.)

---
**Implementation Date**: October 21, 2025  
**Status**: ✅ Complete

