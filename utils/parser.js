/**
 * Parses 9771 token SMS to extract expiry date/time.
 * Example: آپ ٹوکن نمبر 9475396189 سے سواری نمبر LEP-11A-6643 کے لیے 500 روپے کا فیول ریلیف حاصل کر سکتے ہیں۔ یہ ٹوکن ‎19:05 05-Dec‏ تک قابلِ استعمال ہے۔
 */
export function parseTokenSMS(sms) {
  if (!sms) return null;

  // Extract time (HH:MM)
  const timeMatch = sms.match(/(\d{1,2}:\d{2})/);
  const time = timeMatch ? timeMatch[1] : null;

  // Extract date like 05-Dec or 5-Dec
  const dateMatch = sms.match(/(\d{1,2}-[A-Za-z]{3,9})/);
  const dateStr = dateMatch ? dateMatch[1] : null;

  // Extract token number
  const tokenMatch = sms.match(/ٹوکن نمبر\s*(\d+)/);
  const token = tokenMatch ? tokenMatch[1] : null;

  // Extract vehicle number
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
 * Calculate next schedule time = expiry + 1 minute
 * Returns a simple display string for MVP
 */
export function calculateNextSchedule(parsed) {
  if (!parsed) return null;
  return `${parsed.expiryDate} ${parsed.expiryTime} + 1 min`;
}
