import React, { useState } from 'react';
import { View, Text, TextInput, TouchableOpacity, StyleSheet, Alert } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { parseTokenSMS, calculateNextScheduleDate, formatScheduleDate } from '../utils/parser';
import { scheduleReminder, requestNotificationPermission } from '../utils/notifications';

export default function PasteTokenScreen({ navigation }) {
  const [sms, setSms] = useState('');
  const [vehicleType, setVehicleType] = useState('Bike');

  const parseAndSchedule = async () => {
    if (!sms.trim()) {
      Alert.alert('Error', 'Please paste the token message');
      return;
    }

    const parsed = parseTokenSMS(sms);
    if (!parsed) {
      Alert.alert('Could not read expiry', 'Please check the message format and try again.');
      return;
    }

    const nextDateObj = calculateNextScheduleDate(parsed);
    const nextDateLabel = formatScheduleDate(nextDateObj);

    const intervalDays = vehicleType === 'Car' ? 10 : 7;

    const schedule = {
      nextDate: nextDateLabel,
      nextDateISO: nextDateObj ? nextDateObj.toISOString() : null,
      status: 'Pending',
      rawSms: sms,
      parsed,
      vehicleType,
      intervalDays,
      autoSend: true,
      reminder: true,
      updatedAt: new Date().toISOString(),
    };

    await AsyncStorage.setItem('schedule', JSON.stringify(schedule));

    const granted = await requestNotificationPermission();
    if (granted && nextDateObj) {
      await scheduleReminder(nextDateObj);
    }

    Alert.alert(
      'Scheduled',
      `Next TOK set for ${nextDateLabel}\nVehicle: ${vehicleType} (${intervalDays} days)\nToken: ${parsed.token || 'N/A'}`
    );
    navigation.goBack();
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Paste your 9771 token message</Text>
      <Text style={styles.helper}>Select vehicle type then paste the SMS</Text>

      <View style={styles.vehicleRow}>
        <TouchableOpacity
          style={[styles.vehicleBtn, vehicleType === 'Bike' && styles.vehicleBtnActive]}
          onPress={() => setVehicleType('Bike')}
        >
          <Text style={styles.vehicleText}>Bike / Rickshaw (7 days)</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.vehicleBtn, vehicleType === 'Car' && styles.vehicleBtnActive]}
          onPress={() => setVehicleType('Car')}
        >
          <Text style={styles.vehicleText}>Car ≤800cc (10 days)</Text>
        </TouchableOpacity>
      </View>

      <TextInput
        style={styles.input}
        multiline
        placeholder="Paste the full SMS here..."
        value={sms}
        onChangeText={setSms}
      />
      <TouchableOpacity style={styles.btn} onPress={parseAndSchedule}>
        <Text style={styles.btnText}>Schedule Next TOK</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, backgroundColor: '#F8F9FA' },
  title: { fontSize: 20, fontWeight: 'bold', marginBottom: 8 },
  helper: { color: '#6B7280', marginBottom: 16 },
  vehicleRow: { marginBottom: 16 },
  vehicleBtn: {
    backgroundColor: 'white',
    padding: 14,
    borderRadius: 12,
    marginBottom: 8,
    borderWidth: 1,
    borderColor: '#E5E7EB',
  },
  vehicleBtnActive: { borderColor: '#0D7A4F', backgroundColor: '#ECFDF5' },
  vehicleText: { fontWeight: '500' },
  input: {
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 16,
    height: 160,
    textAlignVertical: 'top',
    marginBottom: 20,
  },
  btn: { backgroundColor: '#0D7A4F', padding: 16, borderRadius: 12, alignItems: 'center' },
  btnText: { color: 'white', fontWeight: '600', fontSize: 16 },
});
