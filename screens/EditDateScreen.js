import React, { useState } from 'react';
import { View, Text, TextInput, TouchableOpacity, StyleSheet, Alert } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

export default function EditDateScreen({ navigation }) {
  const [date, setDate] = useState('');

  const save = async () => {
    if (!date) return Alert.alert('Enter a date');
    const current = await AsyncStorage.getItem('schedule') || '{}';
    const parsed = JSON.parse(current);
    parsed.nextDate = date;
    parsed.status = 'Pending';
    await AsyncStorage.setItem('schedule', JSON.stringify(parsed));
    Alert.alert('Updated', 'Schedule date changed');
    navigation.goBack();
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Edit Next TOK Date</Text>
      <TextInput
        style={styles.input}
        placeholder="e.g. 12 Dec 19:06"
        value={date}
        onChangeText={setDate}
      />
      <TouchableOpacity style={styles.btn} onPress={save}>
        <Text style={styles.btnText}>Save</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, backgroundColor: '#F8F9FA' },
  title: { fontSize: 20, fontWeight: 'bold', marginBottom: 20 },
  input: { backgroundColor: 'white', borderRadius: 12, padding: 16, marginBottom: 20 },
  btn: { backgroundColor: '#0D7A4F', padding: 16, borderRadius: 12, alignItems: 'center' },
  btnText: { color: 'white', fontWeight: '600', fontSize: 16 },
});
