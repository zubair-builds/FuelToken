import * as SMS from 'expo-sms';
import { Alert } from 'react-native';

export async function sendTokSMS() {
  const isAvailable = await SMS.isAvailableAsync();
  if (!isAvailable) {
    Alert.alert('SMS not available', 'This device cannot send SMS.');
    return false;
  }

  const { result } = await SMS.sendSMSAsync(['9771'], 'TOK');

  if (result === 'sent') {
    return true;
  } else if (result === 'cancelled') {
    Alert.alert('Cancelled', 'SMS was cancelled.');
    return false;
  } else {
    Alert.alert('Failed', 'Could not send SMS.');
    return false;
  }
}

/**
 * Placeholder for true background auto-send.
 * Full background send requires a native module or foreground service on Android.
 */
export async function attemptAutoSend() {
  // For MVP we fall back to opening the SMS composer
  return await sendTokSMS();
}
