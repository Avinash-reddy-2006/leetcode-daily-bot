# LeetCode Daily Bot (free, no PC needed)

Sends the daily LeetCode problem + a Gemini Java draft to Telegram via GitHub Actions.

## Setup (no card/billing)
1. Create a **public** GitHub repo and push this folder.
2. In repo: **Settings → Secrets and variables → Actions → New repository secret**:
   - `TELEGRAM_BOT_TOKEN` = your bot token
   - `TELEGRAM_CHAT_ID` = your Telegram chat id (e.g. `8514267112`)
   - `GEMINI_API_KEY` = your Gemini API key
3. In repo: **Actions** tab → enable workflows → run **LeetCode Daily Reminder** manually once (`Run workflow`) to test.
4. It will then run daily by cron (`.github/workflows/leetcode-daily.yml`, default 08:00 IST). Edit the cron if you want a different time.

## Notes
- No LeetCode auto-login/submit (ToS-safe). You review/paste/submit manually.
- Rotate any secrets you shared publicly.
- GitHub scheduled runs can be delayed a few minutes.
