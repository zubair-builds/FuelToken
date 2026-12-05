# Fuel Subsidy SMS

React Native (Expo) app that automatically schedules and reminds you to send the next **TOK** SMS to **9771** for Pakistan’s fuel subsidy scheme.

## Features

- Paste last 9771 token SMS → auto-detect expiry time
- Vehicle type selection (Bike/Rickshaw = 7 days, Car = 10 days)
- Auto-schedule next TOK (expiry + 1 minute)
- Optional Reminder notifications
- One-tap SMS send via expo-sms (no special permissions)
- Status tracking (Pending / Sent / Failed)
- History log
- Edit schedule date anytime
- Bilingual UI (English + Urdu)
- Onboarding screen
- Local storage only

## Important

Native background SMS sending was removed to avoid Google Play `SEND_SMS` policy issues. The app uses the safe one-tap composer instead.

## Getting Started

```bash
git clone https://github.com/zubair-builds/FuelToken.git
cd FuelToken
npm install
npx expo start
```

## Building

See `BUILD.md` for EAS signed AAB instructions.

## Play Store

- Listing text: `PLAYSTORE.md`
- Privacy: `PRIVACY.md`

**Package name:** `com.zubair.fuelsubsidysms` (set in app.json — choose carefully, it cannot be changed later)
