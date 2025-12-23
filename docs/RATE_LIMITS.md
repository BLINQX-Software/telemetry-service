# API Rate Limits Guide

This guide explains API rate limits for each platform and how to work within them.

## GitHub API Rate Limits

### Limits
- **Authenticated requests**: 5,000 requests per hour
- **Search API**: 30 requests per minute
- **Unauthenticated**: 60 requests per hour (not recommended)

### How the Tool Handles Rate Limits

The tool now includes:
1. **Rate limit checking** - Logs remaining requests before starting
2. **Efficient queries** - Uses GitHub Search API for pull requests (much faster)
3. **Better error messages** - Shows when rate limit is exceeded and when it resets

### Rate Limit Status

The tool will log rate limit status:
```
[2025-12-23 10:30:00] INFO: GitHub API Rate Limits - Core: 4850/5000, Search: 28/30
```

### If You Hit Rate Limits

**Symptoms:**
- Script pauses/waits for long periods
- Error: "GitHub API rate limit exceeded"

**Solutions:**

1. **Wait for reset** - Rate limits reset every hour
   ```
   Rate limit resets at: 2025-12-23 11:00:00
   ```

2. **Reduce scope** - Export fewer repositories at once
   ```json
   {
     "github": {
       "repos": ["owner/repo1"]  // Start with one repo
     }
   }
   ```

3. **Split exports** - Run multiple exports for different repos
   ```bash
   # Export repo1
   python export_telemetry.py  # config with repo1
   
   # Wait 5 minutes, then export repo2
   python export_telemetry.py  # config with repo2
   ```

4. **Use date ranges wisely** - Smaller date ranges = fewer commits/PRs
   ```json
   {
     "reporting_month": "2025-12"  // One month at a time
   }
   ```

### Checking Your Rate Limit

You can check your current rate limit status:

```bash
curl -H "Authorization: token YOUR_GITHUB_TOKEN" \
  https://api.github.com/rate_limit
```

Or use the test script:
```bash
python test_setup.py
```

## GitLab API Rate Limits

### Limits
- **GitLab.com**: 2,000 requests per minute (per user)
- **Self-hosted**: Configurable by admin (usually higher)

### Best Practices
- GitLab has generous rate limits
- Pagination is automatic in the tool
- Rarely an issue for monthly exports

## Azure DevOps Rate Limits

### Limits
- **Default**: 200 requests per user per minute
- **Varies by organization** - Check with your admin

### Best Practices
- Azure DevOps has reasonable limits
- The tool uses efficient API calls
- Rarely an issue for normal usage

## General Tips

### 1. Start Small
Test with one repository first:
```json
{
  "github": {
    "repos": ["myorg/small-repo"]
  }
}
```

### 2. Monitor Progress
Watch the console output for rate limit warnings:
```
[2025-12-23 10:30:00] WARNING: Low API rate limit: 95 requests remaining
```

### 3. Schedule Wisely
If automating, schedule during off-peak hours:
- Early morning (2-4 AM)
- Weekends
- When fewer team members are active

### 4. Use Incremental Exports
Instead of exporting all repos at once:

**config-batch1.json:**
```json
{
  "github": {
    "repos": ["org/repo1", "org/repo2", "org/repo3"]
  }
}
```

**config-batch2.json:**
```json
{
  "github": {
    "repos": ["org/repo4", "org/repo5", "org/repo6"]
  }
}
```

Run separately:
```bash
python export_telemetry.py  # Uses config.json (batch 1)
# Wait 10 minutes
python export_telemetry.py  # Uses config.json (batch 2)
```

### 5. Optimize Repository Selection
Only export repositories with significant activity:
- Skip archived repositories
- Skip inactive repositories
- Focus on main development repos

## Troubleshooting

### Problem: Script hangs/waits
**Cause:** Hitting rate limit, PyGithub is waiting for reset

**Solution:** 
- Press Ctrl+C to cancel
- Wait for rate limit to reset (check error message for time)
- Reduce number of repositories
- Try again

### Problem: "Rate limit exceeded" error
**Cause:** Too many API requests in short time

**Solution:**
1. Check when limit resets (shown in error message)
2. Wait until reset time
3. Reduce scope of export
4. Try again

### Problem: Very slow export
**Cause:** Large repositories with many commits/PRs

**Solution:**
- This is normal for large repos
- Be patient - the tool is working
- Consider exporting one repo at a time
- Check rate limit status in logs

## Rate Limit Improvements in v1.0.2

✅ **Added rate limit checking** - Shows remaining requests before starting
✅ **Optimized PR fetching** - Uses Search API instead of listing all PRs
✅ **Better error messages** - Shows reset time when limit exceeded
✅ **Progress logging** - Shows count of items retrieved

## Need Help?

If you're consistently hitting rate limits:
1. Review your repository list - are all necessary?
2. Consider splitting into multiple configs
3. Schedule exports during off-peak hours
4. Contact your platform admin about increasing limits (for self-hosted)

