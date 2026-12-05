import { NativeModules, Platform, PermissionsAndroid, Alert } from 'react-native';

const { SmsModule } = NativeModules;

export async function requestSmsPermission() {
  if (Platform.OS !== 'android') return false;
  try {
    const granted = await PermissionsAndroid.request(
      PermissionsAndroid.PERMISSIONS.SEND_SMS,
      {
        title: 'SMS Permission',
        message: 'Fuel Subsidy SMS needs permission to send the TOK message automatically.',
        buttonPositive: 'Allow',
      }
    );
    return granted === PermissionsAndroid.RESULTS.GRANTED;
  } catch (err) {
    return false;
  }
}

export async function sendTokInBackground() {
  if (Platform.OS !== 'android' || !SmsModule) {
    Alert.alert('Not supported', 'Background SMS is only available on Android with the native module.');
    return false;
  }

  const hasPermission = await requestSmsPermission();
  if (!hasPermission) {
    Alert.alert('Permission required', 'Please allow SMS permission to use auto-send.');
    return false;
  }

  try {
    await SmsModule.sendSms('9771', 'TOK');
    return true;
  } catch (e) {
    Alert.alert('Failed', 'Could not send SMS in background.');
    return false;
  }
}
