import React, { useState } from 'react';
import { View, Text, TextInput, TouchableOpacity, StyleSheet, Alert } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

export default function PasteTokenScreen({ navigation }) {
  const [sms, setSms] = useState('');

  const parseAndSchedule = async () => {
    if (!sms.trim()) {
      Alert.alert('Error', 'Please paste the token message');
      return;
    }

    // Simple parser for expiry (example: 19:05 05-Dec)
    const timeMatch = sms.match(/(\d{1,2}:\d{2})/);
    const dateMatch = sms.match(/(\d{1,2}-[A-Za-z]{3})/);

    let nextDate = 'Calculated from expiry + 1 min';
    if (timeMatch && dateMatch) {
      nextDate = `${dateMatch[1]} ${timeMatch[1]} + 1 min`;
    }

    const schedule = {
      nextDate,
      status: 'Pending',
      rawSms: sms,
      autoSend: true,
      reminder: true,
    };

    await AsyncStorage.setItem('schedule', JSON.stringify(schedule));
    Alert.alert('Scheduled', `Next TOK set for ${nextDate}`);
    navigation.goBack();
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Paste your 9771 token message</Text>
      <Text style={styles.helper}>App will read the expiry time and schedule next TOK automatically</Text>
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
  input: { backgroundColor: 'white', borderRadius: 12, padding: 16, height: 180, textAlignVertical: 'top', marginBottom: 20 },
  btn: { backgroundColor: '#0D7A4F', padding: 16, borderRadius: 12, alignItems: 'center' },
  btnText: { color: 'white', fontWeight: '600', fontSize: 16 },
});
