# Build Signed AAB for Google Play

## Prerequisites
- Expo account (expo.dev)
- EAS CLI installed: `npm install -g eas-cli`
- Logged in: `eas login`

## 1. Configure project
```bash
eas build:configure
```

## 2. Create or use existing keystore
EAS can generate and manage the keystore for you (recommended):

```bash
eas credentials
```
Select Android → production → Set up keystore → Generate new keystore.

## 3. Build the signed AAB
```bash
eas build --platform android --profile production
```

This creates an `.aab` file ready for Google Play.

## 4. Download the AAB
After the build finishes, download it from the Expo dashboard or with:
```bash
eas build:list
```

## 5. Upload to Play Console
- Go to Google Play Console
- Create app → Production or Internal testing
- Upload the `.aab` file
- Fill store listing using `PLAYSTORE.md`
- Add privacy policy URL (host `PRIVACY.md`)

## Notes
- First production build requires the keystore to be set up.
- Keep the keystore safe. You cannot update the app without it.
- For testing, use the `preview` profile to generate an APK.

## Quick test APK
```bash
eas build --platform android --profile preview
```
