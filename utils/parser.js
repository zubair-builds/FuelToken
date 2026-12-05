/**
 * Robust parser for 9771 token SMS.
 * Focuses on common expiry patterns.
 */
export function parseTokenSMS(sms) {
  if (!sms || typeof sms !== 'string') return null;

  const clean = sms.replace(/\s+/g, ' ').trim();

  // Prefer explicit expiry patterns
  let time = null;
  let dateStr = null;

  // Time: HH:MM or H:MM
  const timeMatch = clean.match(/(\d{1,2}:\d{2})/);
  if (timeMatch) time = timeMatch[1];

  // Date: look for day + month name (more strict)
  const dateMatch = clean.match(/(\d{1,2})[\s-]+([A-Za-z]{3,9})(?:[\s-]+(\d{4}))?/);
  if (dateMatch) {
    dateStr = dateMatch[1] + '-' + dateMatch[2];
  }

  // Token
  const tokenMatch = clean.match(/(?:token|\u0679وکن)\s*(?:#|number|\u0646مبر)?\s*[:#]?\s*(\d+)/i);
  const token = tokenMatch ? tokenMatch[1] : null;

  if (!time || !dateStr) return null;

  return {
    token,
    expiryTime: time,
    expiryDate: dateStr,
    raw: sms,
  };
}

export function calculateNextScheduleDate(parsed) {
  if (!parsed || !parsed.expiryDate || !parsed.expiryTime) return null;

  try {
    const parts = parsed.expiryDate.split('-');
    const day = parseInt(parts[0], 10);
    const monthStr = (parts[1] || '').toLowerCase();

    const [hours, minutes] = parsed.expiryTime.split(':').map(Number);

    const monthMap = {
      jan: 0, january: 0,
      feb: 1, february: 1,
      mar: 2, march: 2,
      apr: 3, april: 3,
      may: 4,
      jun: 5, june: 5,
      jul: 6, july: 6,
      aug: 7, august: 7,
      sep: 8, september: 8,
      oct: 9, october: 9,
      nov: 10, november: 10,
      dec: 11, december: 11,
    };

    const month = monthMap[monthStr];
    if (month === undefined) return null;

    const now = new Date();
    let year = now.getFullYear();
    const expiry = new Date(year, month, day, hours, minutes);

    if (expiry < now) {
      expiry.setFullYear(year + 1);
    }

    // Next TOK = 1 minute after expiry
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
