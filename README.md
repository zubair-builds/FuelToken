# Fuel Subsidy SMS

React Native (Expo) app that automatically schedules, reminds, and sends the next **TOK** SMS to **9771** for Pakistan’s fuel subsidy scheme.

## Features

- Paste last 9771 token SMS → auto-detect expiry time
- Vehicle type selection (Bike/Rickshaw = 7 days, Car = 10 days)
- Auto-schedule next TOK (expiry + 1 minute)
- Optional **Auto-Send** and **Reminder** (both can be enabled)
- One-tap SMS send (composer fallback)
- Native background SMS send (Android, after prebuild)
- Local notification reminders
- Status tracking (Pending / Sent / Failed)
- History log
- Edit schedule date anytime
- Bilingual UI (English + Urdu) with language switcher
- Onboarding screen
- Local storage only (no backend)

## Tech Stack

- React Native (Expo)
- React Navigation
- AsyncStorage
- expo-notifications
- expo-sms
- Custom Android native module for background SMS

## Project Structure

```
FuelToken/
├── App.js
├── screens/
│   ├── HomeScreen.js
│   ├── PasteTokenScreen.js
│   ├── EditDateScreen.js
│   ├── HistoryScreen.js
│   └── OnboardingScreen.js
├── utils/
│   ├── parser.js
│   ├── notifications.js
│   ├── sms.js
│   ├── smsNative.js
│   └── i18n.js
├── android/                 # Native SMS module (after prebuild)
├── PLAYSTORE.md              # Ready-to-copy Play Store listing
├── PRIVACY.md                # Privacy policy
├── BUILD.md                  # EAS signed AAB build guide
└── eas.json
```

## Getting Started

### 1. Clone & Install
```bash
git clone https://github.com/zubair-builds/FuelToken.git
cd FuelToken
npm install
```

### 2. Run in Expo Go
```bash
npx expo start
```

### 3. Enable Native Background SMS (Optional)
```bash
npx expo prebuild
npx expo run:android
```
See `README_NATIVE.md` for details.

## Building for Google Play

Follow the instructions in **[BUILD.md](BUILD.md)** to generate a signed AAB using EAS.

```bash
eas build --platform android --profile production
```

## Play Store Assets

- Short & full description → `PLAYSTORE.md`
- Privacy policy → `PRIVACY.md`

## Important Notes

- This is an **independent utility app**. It is **not** affiliated with any government department or the official 9771 scheme.
- Auto-Send requires the `SEND_SMS` permission and a native build.
- Google Play has strict policies around SMS permissions. Use Auto-Send carefully and explain it clearly to users.
- All data stays on the device. No backend, no analytics.

## License

Private / All rights reserved (update as needed).
