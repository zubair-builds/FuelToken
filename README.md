# Fuel Subsidy SMS

React Native (Expo) MVP for auto-scheduling, auto-sending, and auto-reminding the next 9771 TOK SMS for Pakistan fuel subsidy.

## Features (Phase 1)
- Onboarding screen
- Bilingual UI (English + Urdu) with language switcher
- Improved SMS parser (handles more message variations)
- Vehicle type selection (Bike = 7 days, Car = 10 days)
- Auto-schedule next TOK (expiry + 1 min)
- Optional Auto-Send + Reminder
- One-tap SMS send via expo-sms
- Local notification reminder
- Status tracking + History
- Edit date anytime
- Privacy note included
- Play Store description ready

## Setup
```bash
npm install
npx expo start
```

## Testing
- SMS and notifications work best on a real Android device
- Grant notification permission when prompted

## Notes
- Auto-send currently opens the SMS composer (full background send needs extra native work)
- This is an independent utility app, not affiliated with any government body
- See PRIVACY.md and PLAYSTORE.md
