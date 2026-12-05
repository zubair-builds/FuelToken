# FuelToken

React Native (Expo) MVP for auto-scheduling, auto-sending, and auto-reminding the next 9771 TOK SMS for Pakistan fuel subsidy.

## Features (Phase 1)
- Paste 9771 token SMS → auto-detect expiry (Urdu SMS parser)
- Auto-schedule next TOK (expiry + 1 min)
- Optional Auto-Send + Reminder (both can be on)
- Local notification reminder (expo-notifications)
- Status tracking (Pending / Sent / Failed) with manual mark buttons
- Edit date anytime
- Local storage only (AsyncStorage)

## Setup
```bash
npm install
npx expo start
```

## Notes
- Auto-send requires SEND_SMS permission on Android (full background send needs additional native setup)
- Reminder mode works with notifications only
- Parser handles common 9771 Urdu SMS format
- This is an independent utility app, not affiliated with any government body
