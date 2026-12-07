# Horae: A Prayer Companion (PWA)

A Progressive Web App for structured daily prayer. It installs to a phone's home screen, works offline, stores data on the device, and can sync between devices through Supabase. I designed and built it as a personal project, testing it on an iPhone and working around the limits of iOS PWAs along the way.

**Live demo:** https://kiaandoolabh.github.io/horae-prayer-app/ (installable on a phone: open it, then choose Add to Home Screen)

## Features

- **Today:** an ACTS prayer flow (Adoration, Confession, Thanksgiving, Supplication), a daily theme with a scripture reference, a streak counter, and a rotating list of people to pray for.
- **People:** individual prayer requests with tags and last-prayed times. The people prayed for least recently come up first.
- **Petitions:** specific requests with urgency flags and an answered-prayer journal.
- **World:** a weekly rotation through world regions.
- **Scripture:** verse text can be fetched from the ESV API with your own free token, or pasted in by hand. ESV text isn't bundled, for copyright reasons.
- **Daily rotation:** randomized content uses an FNV-1a hash of the date plus a salt, so it stays the same all day and changes at midnight.

## Architecture

| Part | Tech |
|---|---|
| App | One `index.html` file (HTML, CSS, vanilla JS), with `localStorage` for data |
| Sync | Supabase (Postgres). Changes are pushed in the background, and other devices pull them when opened. |
| Offline / install | `sw.js` service worker (cache-first) and `manifest.json` |
| Scheduled notifications | `supabase/functions/horae-push`: a Supabase Edge Function (Deno) run by `pg_cron`. It reads each user's prayer hours and push subscription, then sends Web Push notifications with VAPID keys through the `web-push` library. |
| Hosting | Netlify or GitHub Pages (static) |

Notifications run on the server because iOS PWAs can't schedule reliable notifications in the background on their own. All secrets (VAPID keys, Supabase service role) are read from environment variables, and none are in this repo.

## Running locally

```bash
python -m http.server 8000      # then open http://localhost:8000
```

To install it on a phone, deploy the folder to Netlify Drop or GitHub Pages, open the URL, then choose **Share → Add to Home Screen** (iOS) or **Install app** (Android).

## Deploying the push function

```bash
supabase functions deploy horae-push
supabase secrets set VAPID_PUBLIC_KEY=... VAPID_PRIVATE_KEY=... VAPID_SUBJECT=mailto:you@example.com
```

Scripture quotations are from the ESV® Bible © 2001 by Crossway.
