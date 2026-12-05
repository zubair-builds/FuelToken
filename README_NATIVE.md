# Native Background SMS Setup

This project now includes an Android native module for true background SMS sending.

## Requirements
- Android only
- Bare workflow or custom dev client (not pure Expo Go)
- SEND_SMS permission

## Steps to enable

1. Eject or prebuild:
   ```bash
   npx expo prebuild
   ```

2. Register the package in `MainApplication.java` (or Kotlin equivalent):
   ```java
   packages.add(new SmsPackage());
   ```

3. Add permission to `AndroidManifest.xml`:
   ```xml
   <uses-permission android:name="android.permission.SEND_SMS" />
   ```

4. Rebuild the app:
   ```bash
   npx expo run:android
   ```

## Usage
The `sendTokInBackground()` function in `utils/smsNative.js` will send the TOK SMS without opening the messaging app.

**Note:** Google Play has strict policies around SMS permissions. Use this feature carefully and only when the user explicitly enables Auto-Send.
