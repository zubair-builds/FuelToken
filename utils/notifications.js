import * as Notifications from 'expo-notifications';

Notifications.setNotificationHandler({
  handleNotification: async () => ({
    shouldShowBanner: true,
    shouldShowList: true,
    shouldPlaySound: true,
    shouldSetBadge: false,
  }),
});

export async function requestNotificationPermission() {
  const { status } = await Notifications.requestPermissionsAsync();
  return status === 'granted';
}

export async function scheduleReminder(date, title = 'Next TOK Available') {
  if (!date || !(date instanceof Date)) {
    // Fallback: schedule in 15 seconds for testing
    await Notifications.scheduleNotificationAsync({
      content: {
        title,
        body: 'Your next fuel token is available. Time to send TOK to 9771.',
        data: { type: 'tok_reminder' },
      },
      trigger: { type: Notifications.SchedulableTriggerInputTypes.TIME_INTERVAL, seconds: 15 },
    });
    return;
  }

  // Schedule real notification at the calculated time
  await Notifications.scheduleNotificationAsync({
    content: {
      title,
      body: 'Your next fuel token is available. Time to send TOK to 9771.',
      data: { type: 'tok_reminder' },
    },
    trigger: { type: Notifications.SchedulableTriggerInputTypes.DATE, date },
  });
}

export async function cancelAllReminders() {
  await Notifications.cancelAllScheduledNotificationsAsync();
}
