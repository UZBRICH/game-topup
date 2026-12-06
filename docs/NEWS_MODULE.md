# Gaming news module

The storefront includes a multilingual news centre for game updates, new releases, esports, promotions and platform announcements.

## Publishing
- Operators use /{language}/admin/news to create and edit articles.
- Each article requires Uzbek, Russian and English headlines, summaries and body text.
- Drafts are private. Published articles appear in the news index, article pages, homepage highlights and sitemap.
- Optional publish_at scheduling keeps an article hidden until its scheduled time.
- Cover images must use HTTPS or a local /static/ path. Article text is plain text and safely escaped by Jinja.

## Optional Telegram channel announcements
Set NEWS_TELEGRAM_CHANNEL_ID to the Telegram channel ID and configure BOT_TOKEN as usual. Add the bot as an administrator with permission to post. Operators can manually send a published article from the news manager. No customer DMs or automatic broadcasts are sent.

Telegram announcements are manual and require an explicit operator action. Verify channel membership and posting permissions before enabling this setting.
