# Fuel Subsidy SMS

React Native (Expo) MVP for auto-scheduling, auto-sending, and auto-reminding the next 9771 TOK SMS for Pakistan fuel subsidy.

## Features (Phase 1)
- Onboarding screen
- Bilingual UI text (English + Urdu) with language switcher
- Paste 9771 token SMS → auto-detect expiry (Urdu SMS parser)
- Vehicle type selection (Bike = 7 days, Car = 10 days)
- Auto-schedule next TOK (expiry + 1 min)
- Optional Auto-Send + Reminder (both can be on)
- One-tap SMS send via expo-sms
- Local notification reminder
- Status tracking (Pending / Sent / Failed)
- History log
- Edit date anytime
- Better error handling
- Local storage only (AsyncStorage)

## Setup
```bash
npm install
npx expo start
```

## Notes
- Auto-send currently opens the SMS composer (true background send needs extra native work)
- Reminder mode works with notifications only
- This is an independent utility app, not affiliated with any government body
