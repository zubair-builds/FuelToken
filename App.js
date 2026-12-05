import React, { useState, useEffect } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import AsyncStorage from '@react-native-async-storage/async-storage';
import HomeScreen from './screens/HomeScreen';
import PasteTokenScreen from './screens/PasteTokenScreen';
import EditDateScreen from './screens/EditDateScreen';
import HistoryScreen from './screens/HistoryScreen';
import OnboardingScreen from './screens/OnboardingScreen';

const Stack = createNativeStackNavigator();

export default function App() {
  const [initialRoute, setInitialRoute] = useState(null);

  useEffect(() => {
    (async () => {
      const onboarded = await AsyncStorage.getItem('onboarded');
      setInitialRoute(onboarded ? 'Home' : 'Onboarding');
    })();
  }, []);

  if (!initialRoute) return null;

  return (
    <NavigationContainer>
      <Stack.Navigator initialRouteName={initialRoute}>
        <Stack.Screen name="Onboarding" component={OnboardingScreen} options={{ headerShown: false }} />
        <Stack.Screen name="Home" component={HomeScreen} options={{ title: 'Fuel Subsidy SMS' }} />
        <Stack.Screen name="PasteToken" component={PasteTokenScreen} options={{ title: 'Paste Token' }} />
        <Stack.Screen name="EditDate" component={EditDateScreen} options={{ title: 'Edit Schedule' }} />
        <Stack.Screen name="History" component={HistoryScreen} options={{ title: 'History' }} />
      </Stack.Navigator>
    </NavigationContainer>
  );
}
