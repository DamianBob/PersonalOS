# Changelog [2026-01-28]

## Updated: dispatcher/integrations/google_calendar.py

### Critical Fixes
- **Fixed UTC timezone hardcoding**: Added configurable timezone with auto-fetch from calendar settings. Events now respect user's actual timezone instead of forcing UTC.
- **Replaced deprecated `datetime.utcnow()`**: Updated to `datetime.now(timezone.utc)` to avoid Python deprecation warnings.
- **Fixed token refresh race condition**: Added `asyncio.Lock` to prevent concurrent refresh attempts that could corrupt token.json.

### High Priority Fixes
- **Added retry logic with exponential backoff**: Integrated tenacity library for automatic retry on transient API failures (3 attempts, 2-10s backoff).
- **Rate limit and quota handling**: Special handling for 429 (rate limit) and 403 (quota exceeded) errors with descriptive error messages.
- **Input validation**: Title length (max 1024 chars), email format regex, and date order validation (start < end) to prevent invalid API calls.
- **Secure file permissions**: token.json now created with 0o600 permissions (owner read/write only) on Unix systems.
- **Path traversal protection**: Validate credentials and token paths stay within project root.

### Breaking Changes
- `_get_service()` is now async - must use `await`
- Constructor may raise `ValueError` if paths escape project root

### Reason
Addresses all Critical and High Priority issues from dispatcher code review:
1. User-facing timezone bugs causing events to appear at wrong times
2. Security vulnerabilities (path traversal, insecure file permissions)
3. Race condition in concurrent token refresh
4. Poor error handling for quota/rate limits
5. Deprecated API usage causing warnings

### Dependencies Added
- `tenacity>=8.0.0` (added to dispatcher/requirements.txt)

---

## Technical Details

**Timezone Resolution Chain:**
1. User-provided timezone parameter
2. Auto-fetch from Google Calendar settings API
3. Fallback to UTC

**Retry Strategy:**
- Max attempts: 3
- Backoff: Exponential (2s min, 10s max)
- Retryable errors: All HttpError except quota/permission
- Special handling: 429 (parse Retry-After header), 403 (check for quota)

**Security Enhancements:**
- Path validation: `Path.is_relative_to(project_root)`
- File permissions: `os.chmod(token_path, 0o600)` on Unix
- Token refresh: Protected by asyncio.Lock with double-check pattern

**Input Validation:**
- Title: Non-empty, max 1024 chars (Google API limit)
- Email: Regex pattern `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$`
- Dates: Start must be < end

---

**Related Files:**
- `dispatcher/integrations/google_calendar.py` (fixed)
- `dispatcher/requirements.txt` (added tenacity)
- `.tmp/parallel_fix_plan.md` (Stream 2)
- `.tmp/stream2_completion_summary.md` (verification)
