package com.fueltoken;

import android.Manifest;
import android.content.pm.PackageManager;
import android.telephony.SmsManager;
import androidx.core.app.ActivityCompat;
import com.facebook.react.bridge.ReactApplicationContext;
import com.facebook.react.bridge.ReactContextBaseJavaModule;
import com.facebook.react.bridge.ReactMethod;
import com.facebook.react.bridge.Promise;

public class SmsModule extends ReactContextBaseJavaModule {
  private static ReactApplicationContext reactContext;

  SmsModule(ReactApplicationContext context) {
    super(context);
    reactContext = context;
  }

  @Override
  public String getName() {
    return "SmsModule";
  }

  @ReactMethod
  public void sendSms(String phoneNumber, String message, Promise promise) {
    try {
      if (ActivityCompat.checkSelfPermission(reactContext, Manifest.permission.SEND_SMS) != PackageManager.PERMISSION_GRANTED) {
        promise.reject("PERMISSION_DENIED", "SEND_SMS permission not granted");
        return;
      }

      SmsManager smsManager = SmsManager.getDefault();
      smsManager.sendTextMessage(phoneNumber, null, message, null, null);
      promise.resolve(true);
    } catch (Exception e) {
      promise.reject("SMS_FAILED", e.getMessage());
    }
  }
}
