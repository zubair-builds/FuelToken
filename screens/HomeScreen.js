import React, { useState, useCallback } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, Switch, Alert } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useFocusEffect } from '@react-navigation/native';
import { sendTokSMS } from '../utils/sms';

export default function HomeScreen({ navigation }) {
  const [nextDate, setNextDate] = useState('Not set');
  const [status, setStatus] = useState('Pending');
  const [autoSend, setAutoSend] = useState(false);
  const [reminder, setReminder] = useState(true);
  const [vehicleType, setVehicleType] = useState('Bike');

  const loadData = async () => {
    const data = await AsyncStorage.getItem('schedule');
    if (data) {
      const parsed = JSON.parse(data);
      setNextDate(parsed.nextDate || 'Not set');
      setStatus(parsed.status || 'Pending');
      setAutoSend(!!parsed.autoSend);
      setReminder(parsed.reminder !== false);
      setVehicleType(parsed.vehicleType || 'Bike');
    }
  };

  useFocusEffect(
    useCallback(() => {
      loadData();
    }, [])
  );

  const saveSettings = async (key, value) => {
    const current = (await AsyncStorage.getItem('schedule')) || '{}';
    const parsed = JSON.parse(current);
    parsed[key] = value;
    await AsyncStorage.setItem('schedule', JSON.stringify(parsed));
  };

  const addToHistory = async (entry) => {
    const current = (await AsyncStorage.getItem('history')) || '[]';
    const list = JSON.parse(current);
    list.unshift(entry);
    await AsyncStorage.setItem('history', JSON.stringify(list.slice(0, 50)));
  };

  const handleSendNow = async () => {
    const success = await sendTokSMS();
    if (success) {
      await addToHistory({
        date: new Date().toLocaleString(),
        status: 'Sent',
        detail: 'Manual send',
      });
      const current = (await AsyncStorage.getItem('schedule')) || '{}';
      const parsed = JSON.parse(current);
      parsed.status = 'Sent';
      await AsyncStorage.setItem('schedule', JSON.stringify(parsed));
      setStatus('Sent');
      Alert.alert('Sent', 'TOK SMS sent successfully');
    }
  };

  const markAsSent = async () => {
    await addToHistory({
      date: new Date().toLocaleString(),
      status: 'Sent',
      detail: 'Marked manually',
    });
    const current = (await AsyncStorage.getItem('schedule')) || '{}';
    const parsed = JSON.parse(current);
    parsed.status = 'Sent';
    await AsyncStorage.setItem('schedule', JSON.stringify(parsed));
    setStatus('Sent');
  };

  const markAsFailed = async () => {
    await addToHistory({
      date: new Date().toLocaleString(),
      status: 'Failed',
      detail: 'Marked manually',
    });
    const current = (await AsyncStorage.getItem('schedule')) || '{}';
    const parsed = JSON.parse(current);
    parsed.status = 'Failed';
    await AsyncStorage.setItem('schedule', JSON.stringify(parsed));
    setStatus('Failed');
  };

  return (
    <View style={styles.container}>
      <View style={styles.card}>
        <Text style={styles.label}>Next TOK ({vehicleType})</Text>
        <Text style={styles.date}>{nextDate}</Text>
        <View
          style={[
            styles.badge,
            status === 'Sent' ? styles.success : status === 'Failed' ? styles.fail : styles.pending,
          ]}
        >
          <Text style={styles.badgeText}>{status}</Text>
        </View>
      </View>

      <View style={styles.toggleRow}>
        <Text>Auto-Send</Text>
        <Switch
          value={autoSend}
          onValueChange={(v) => {
            setAutoSend(v);
            saveSettings('autoSend', v);
          }}
        />
      </View>
      <View style={styles.toggleRow}>
        <Text>Reminder</Text>
        <Switch
          value={reminder}
          onValueChange={(v) => {
            setReminder(v);
            saveSettings('reminder', v);
          }}
        />
      </View>

      <TouchableOpacity style={styles.btn} onPress={() => navigation.navigate('PasteToken')}>
        <Text style={styles.btnText}>Paste New Token</Text>
      </TouchableOpacity>
      <TouchableOpacity style={styles.btnSecondary} onPress={() => navigation.navigate('EditDate')}>
        <Text style={styles.btnText}>Edit Date</Text>
      </TouchableOpacity>
      <TouchableOpacity style={styles.btn} onPress={handleSendNow}>
        <Text style={styles.btnText}>Send Now</Text>
      </TouchableOpacity>
      <TouchableOpacity style={styles.btnSecondary} onPress={markAsSent}>
        <Text style={styles.btnText}>Mark as Sent</Text>
      </TouchableOpacity>
      <TouchableOpacity style={styles.btnSecondary} onPress={markAsFailed}>
        <Text style={styles.btnText}>Mark as Failed</Text>
      </TouchableOpacity>
      <TouchableOpacity style={styles.btnSecondary} onPress={() => navigation.navigate('History')}>
        <Text style={styles.btnText}>View History</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, backgroundColor: '#F8F9FA' },
  card: {
    backgroundColor: 'white',
    padding: 24,
    borderRadius: 16,
    marginBottom: 24,
    alignItems: 'center',
  },
  label: { fontSize: 16, color: '#6B7280' },
  date: { fontSize: 28, fontWeight: 'bold', marginVertical: 8, color: '#0D7A4F' },
  badge: { paddingHorizontal: 16, paddingVertical: 6, borderRadius: 20, marginTop: 8 },
  pending: { backgroundColor: '#FEF3C7' },
  success: { backgroundColor: '#D1FAE5' },
  fail: { backgroundColor: '#FEE2E2' },
  badgeText: { fontWeight: '600' },
  toggleRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
    backgroundColor: 'white',
    padding: 16,
    borderRadius: 12,
  },
  btn: {
    backgroundColor: '#0D7A4F',
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
    marginBottom: 12,
  },
  btnSecondary: {
    backgroundColor: '#E5E7EB',
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
    marginBottom: 12,
  },
  btnText: { color: 'white', fontWeight: '600', fontSize: 16 },
});
