# FuelToken

React Native (Expo) MVP for auto-scheduling, auto-sending, and auto-reminding the next 9771 TOK SMS for Pakistan fuel subsidy.

## Features (Phase 1)
- Paste 9771 token SMS → auto-detect expiry
- Auto-schedule next TOK (expiry + 1 min)
- Optional Auto-Send + Reminder (both can be on)
- Status tracking (Pending / Sent / Failed)
- Edit date anytime
- Local storage only

## Setup
```bash
npm install
npx expo start
```

## Notes
- Auto-send requires SEND_SMS permission on Android
- Reminder mode works without SMS permission
- This is an independent utility app, not affiliated with any government body
