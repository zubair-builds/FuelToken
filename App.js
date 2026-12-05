import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import HomeScreen from './screens/HomeScreen';
import PasteTokenScreen from './screens/PasteTokenScreen';
import EditDateScreen from './screens/EditDateScreen';
import HistoryScreen from './screens/HistoryScreen';

const Stack = createNativeStackNavigator();

export default function App() {
  return (
    <NavigationContainer>
      <Stack.Navigator initialRouteName="Home">
        <Stack.Screen name="Home" component={HomeScreen} options={{ title: 'FuelToken' }} />
        <Stack.Screen name="PasteToken" component={PasteTokenScreen} options={{ title: 'Paste Token' }} />
        <Stack.Screen name="EditDate" component={EditDateScreen} options={{ title: 'Edit Schedule' }} />
        <Stack.Screen name="History" component={HistoryScreen} options={{ title: 'History' }} />
      </Stack.Navigator>
    </NavigationContainer>
  );
}
