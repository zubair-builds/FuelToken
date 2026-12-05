import React, { useState, useCallback } from 'react';
import { View, Text, StyleSheet, FlatList } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useFocusEffect } from '@react-navigation/native';
import { t } from '../utils/i18n';

export default function HistoryScreen() {
  const [history, setHistory] = useState([]);

  const loadHistory = async () => {
    try {
      const data = await AsyncStorage.getItem('history');
      setHistory(data ? JSON.parse(data) : []);
    } catch (e) {
      setHistory([]);
    }
  };

  useFocusEffect(
    useCallback(() => {
      loadHistory();
    }, [])
  );

  const renderItem = ({ item }) => (
    <View style={styles.item}>
      <Text style={styles.date}>{item.date}</Text>
      <Text style={styles.status}>Status: {item.status}</Text>
      <Text style={styles.detail}>{item.detail || ''}</Text>
    </View>
  );

  return (
    <View style={styles.container}>
      <Text style={styles.title}>{t('history')}</Text>
      {history.length === 0 ? (
        <Text style={styles.empty}>{t('historyEmpty')}</Text>
      ) : (
        <FlatList data={history} keyExtractor={(item, i) => i.toString()} renderItem={renderItem} />
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, backgroundColor: '#F8F9FA' },
  title: { fontSize: 22, fontWeight: 'bold', marginBottom: 16 },
  empty: { color: '#6B7280', textAlign: 'center', marginTop: 40 },
  item: { backgroundColor: 'white', padding: 16, borderRadius: 12, marginBottom: 12 },
  date: { fontWeight: '600', marginBottom: 4 },
  status: { color: '#0D7A4F' },
  detail: { color: '#6B7280', fontSize: 13, marginTop: 4 },
});
