/**
 * More robust parser for 9771 token SMS.
 * Handles variations in spacing, date formats, and Urdu text.
 */
export function parseTokenSMS(sms) {
  if (!sms || typeof sms !== 'string') return null;

  const clean = sms.replace(/\s+/g, ' ').trim();

  // Time (HH:MM or H:MM)
  const timeMatch = clean.match(/(\d{1,2}:\d{2})/);
  const time = timeMatch ? timeMatch[1] : null;

  // Date patterns: 05-Dec, 5-Dec, 05 Dec, 5 December, etc.
  const dateMatch = clean.match(/(\d{1,2}[\s-]+[A-Za-z]{3,9})/);
  const dateStr = dateMatch ? dateMatch[1].replace(/\s+/g, '-') : null;

  // Token number
  const tokenMatch = clean.match(/ٹوکن\s*نمبر\s*[:\s]*(\d+)/i) || clean.match(/token\s*(?:number)?\s*[:\s]*(\d+)/i);
  const token = tokenMatch ? tokenMatch[1] : null;

  // Vehicle number
  const vehicleMatch = clean.match(/سواری\s*نمبر\s*[:\s]*([A-Z0-9-]+)/i) || clean.match(/vehicle\s*(?:number)?\s*[:\s]*([A-Z0-9-]+)/i);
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

export function calculateNextScheduleDate(parsed) {
  if (!parsed || !parsed.expiryDate || !parsed.expiryTime) return null;

  try {
    const parts = parsed.expiryDate.split(/[-\s]+/);
    const day = parseInt(parts[0], 10);
    const monthStr = parts[1] || '';

    const [hours, minutes] = parsed.expiryTime.split(':').map(Number);

    const monthMap = {
      jan: 0, feb: 1, mar: 2, apr: 3, may: 4, jun: 5,
      jul: 6, aug: 7, sep: 8, oct: 9, nov: 10, dec: 11,
      january: 0, february: 1, march: 2, april: 3, june: 5,
      july: 6, august: 7, september: 8, october: 9, november: 10, december: 11,
    };
    const month = monthMap[monthStr.toLowerCase()] ?? 0;

    const now = new Date();
    let year = now.getFullYear();
    const expiry = new Date(year, month, day, hours, minutes);

    if (expiry < now) {
      expiry.setFullYear(year + 1);
    }

    expiry.setMinutes(expiry.getMinutes() + 1);
    return expiry;
  } catch (e) {
    return null;
  }
}

export function formatScheduleDate(date) {
  if (!date || !(date instanceof Date) || isNaN(date)) return 'Not set';
  return date.toLocaleString('en-PK', {
    day: 'numeric',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
  });
}
