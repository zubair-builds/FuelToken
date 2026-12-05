import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { t } from '../utils/i18n';

export default function OnboardingScreen({ navigation }) {
  const finish = async () => {
    await AsyncStorage.setItem('onboarded', 'true');
    navigation.replace('Home');
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>{t('onboardingTitle')}</Text>
      <Text style={styles.body}>{t('onboardingBody')}</Text>
      <Text style={styles.urdu}>{t('onboardingBody', 'ur')}</Text>
      <TouchableOpacity style={styles.btn} onPress={finish}>
        <Text style={styles.btnText}>{t('getStarted')}</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, justifyContent: 'center', padding: 32, backgroundColor: '#F8F9FA' },
  title: { fontSize: 28, fontWeight: 'bold', marginBottom: 16, color: '#0D7A4F', textAlign: 'center' },
  body: { fontSize: 16, color: '#374151', marginBottom: 12, textAlign: 'center', lineHeight: 24 },
  urdu: { fontSize: 16, color: '#374151', marginBottom: 32, textAlign: 'center', lineHeight: 26 },
  btn: { backgroundColor: '#0D7A4F', padding: 16, borderRadius: 12, alignItems: 'center' },
  btnText: { color: 'white', fontWeight: '600', fontSize: 16 },
});
