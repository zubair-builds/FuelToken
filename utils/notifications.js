import * as Notifications from 'expo-notifications';
import { Platform } from 'react-native';

Notifications.setNotificationHandler({
  handleNotification: async () => ({
    shouldShowAlert: true,
    shouldPlaySound: true,
    shouldSetBadge: false,
  }),
});

export async function requestNotificationPermission() {
  const { status } = await Notifications.requestPermissionsAsync();
  return status === 'granted';
}

export async function scheduleReminder(nextDateLabel, title = 'Next TOK Available') {
  // For MVP we schedule a test notification in 10 seconds
  // In production, parse nextDateLabel into a real Date and use that
  await Notifications.scheduleNotificationAsync({
    content: {
      title,
      body: `Your next fuel token is available. Time to send TOK to 9771.`,
      data: { type: 'tok_reminder' },
    },
    trigger: { seconds: 10 },
  });
}

export async function cancelAllReminders() {
  await Notifications.cancelAllScheduledNotificationsAsync();
}
