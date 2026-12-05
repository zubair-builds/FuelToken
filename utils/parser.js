/**
 * Parses 9771 token SMS to extract expiry date/time.
 * Example: آپ ٹوکن نمبر 9475396189 سے سواری نمبر LEP-11A-6643 کے لیے 500 روپے کا فیول ریلیف حاصل کر سکتے ہیں۔ یہ ٹوکن ‎19:05 05-Dec‏ تک قابلِ استعمال ہے۔
 */
export function parseTokenSMS(sms) {
  if (!sms) return null;

  const timeMatch = sms.match(/(\d{1,2}:\d{2})/);
  const time = timeMatch ? timeMatch[1] : null;

  const dateMatch = sms.match(/(\d{1,2}-[A-Za-z]{3,9})/);
  const dateStr = dateMatch ? dateMatch[1] : null;

  const tokenMatch = sms.match(/ٹوکن نمبر\s*(\d+)/);
  const token = tokenMatch ? tokenMatch[1] : null;

  const vehicleMatch = sms.match(/سواری نمبر\s*([A-Z0-9-]+)/i);
  const vehicle = vehicleMatch ? vehicleMatch[1] : null;

  if (!time || !dateStr) return null;

  return {
    token,
    vehicle,
    expiryTime: time,
    expiryDate: dateStr,
    raw: sms,
  };
}

/**
 * Build a real Date object from parsed expiry and add 1 minute.
 * Falls back to a simple string if parsing fails.
 */
export function calculateNextScheduleDate(parsed) {
  if (!parsed || !parsed.expiryDate || !parsed.expiryTime) return null;

  try {
    // Example: "05-Dec" + "19:05"
    const [day, monthStr] = parsed.expiryDate.split('-');
    const [hours, minutes] = parsed.expiryTime.split(':').map(Number);

    const monthMap = {
      Jan: 0, Feb: 1, Mar: 2, Apr: 3, May: 4, Jun: 5,
      Jul: 6, Aug: 7, Sep: 8, Oct: 9, Nov: 10, Dec: 11,
    };
    const month = monthMap[monthStr] ?? 0;

    const now = new Date();
    let year = now.getFullYear();
    const expiry = new Date(year, month, Number(day), hours, minutes);

    // If the date has already passed this year, assume next year
    if (expiry < now) {
      expiry.setFullYear(year + 1);
    }

    // Add 1 minute
    expiry.setMinutes(expiry.getMinutes() + 1);

    return expiry;
  } catch (e) {
    return null;
  }
}

export function formatScheduleDate(date) {
  if (!date) return 'Not set';
  return date.toLocaleString('en-PK', {
    day: 'numeric',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
  });
}
