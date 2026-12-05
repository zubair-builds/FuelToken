import AsyncStorage from '@react-native-async-storage/async-storage';

export const translations = {
  en: {
    appName: 'Fuel Subsidy SMS',
    nextTok: 'Next TOK',
    pasteNew: 'Paste New Token',
    editDate: 'Edit Date',
    sendNow: 'Send Now',
    markSent: 'Mark as Sent',
    markFailed: 'Mark as Failed',
    history: 'History',
    autoSend: 'Auto-Send',
    reminder: 'Reminder',
    pasteTitle: 'Paste your 9771 token message',
    pasteHelper: 'Select vehicle type then paste the SMS',
    scheduleBtn: 'Schedule Next TOK',
    bike: 'Bike / Rickshaw (7 days)',
    car: 'Car ≤800cc (10 days)',
    onboardingTitle: 'Welcome to Fuel Subsidy SMS',
    onboardingBody: 'Paste your last 9771 token SMS once. The app will auto-schedule the next TOK for you.',
    getStarted: 'Get Started',
    historyEmpty: 'No history yet',
    errorPaste: 'Please paste the token message',
    errorParse: 'Could not read expiry. Please check the message format.',
    scheduled: 'Scheduled',
    sent: 'Sent',
    failed: 'Failed',
    pending: 'Pending',
    language: 'Language',
  },
  ur: {
    appName: 'فیول سبسڈی SMS',
    nextTok: 'اگلا TOK',
    pasteNew: 'نیا ٹوکن پیسٹ کریں',
    editDate: 'تاریخ تبدیل کریں',
    sendNow: 'ابھی بھیجیں',
    markSent: 'بھیج دیا گیا',
    markFailed: 'ناکام ہوا',
    history: 'ہسٹری',
    autoSend: 'آٹو سینڈ',
    reminder: 'ریمائنڈر',
    pasteTitle: 'اپنا 9771 ٹوکن میسج پیسٹ کریں',
    pasteHelper: 'گاڑی کی قسم منتخب کریں پھر میسج پیسٹ کریں',
    scheduleBtn: 'اگلا TOK شیڈول کریں',
    bike: 'بائیک / رکشا (7 دن)',
    car: 'کار ≤800cc (10 دن)',
    onboardingTitle: 'فیول سبسڈی SMS میں خوش آمدید',
    onboardingBody: 'اپنا آخری 9771 ٹوکن میسج ایک بار پیسٹ کریں۔ ایپ اگلا TOK خود شیڈول کر دے گی۔',
    getStarted: 'شروع کریں',
    historyEmpty: 'ابھی کوئی ہسٹری نہیں',
    errorPaste: 'براہ کرم ٹوکن میسج پیسٹ کریں',
    errorParse: 'ایکسپائری نہیں پڑھ سکی۔ میسج چیک کریں۔',
    scheduled: 'شیڈول ہو گیا',
    sent: 'بھیج دیا گیا',
    failed: 'ناکام',
    pending: 'زیر التوا',
    language: 'زبان',
  },
};

let currentLang = 'en';

export async function loadLanguage() {
  const saved = await AsyncStorage.getItem('language');
  if (saved === 'ur' || saved === 'en') {
    currentLang = saved;
  }
  return currentLang;
}

export async function setLanguage(lang) {
  currentLang = lang;
  await AsyncStorage.setItem('language', lang);
}

export function getLanguage() {
  return currentLang;
}

export function t(key) {
  return translations[currentLang]?.[key] || translations.en[key] || key;
}
