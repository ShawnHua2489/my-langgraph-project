// Simple test UI component for Gen UI
// Minimal React component without Tailwind

import React from 'react';

interface SimpleWeatherProps {
  City: string;
  Temperature: string;
  Condition: string;
}

const SimpleWeatherComponent: React.FC<SimpleWeatherProps> = (props) => {
  const { City, Temperature, Condition } = props;

  // Simple inline styles instead of Tailwind
  const styles = {
    container: {
      padding: '16px',
      borderRadius: '8px',
      backgroundColor: '#f0f9ff',
      border: '1px solid #bae6fd',
      boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
      margin: '8px 0',
    },
    header: {
      display: 'flex',
      alignItems: 'center',
      marginBottom: '12px',
    },
    city: {
      fontSize: '20px',
      fontWeight: 'bold',
      color: '#1e293b',
      margin: '0',
    },
    condition: {
      fontSize: '14px',
      color: '#475569',
      margin: '4px 0 0 0',
      textTransform: 'capitalize' as const,
    },
    temperature: {
      fontSize: '24px',
      fontWeight: 'bold',
      color: '#0f172a',
      margin: '0',
    },
    icon: {
      fontSize: '32px',
      marginRight: '12px',
    }
  };

  // Simple icon mapping
  const getWeatherIcon = (condition: string) => {
    const cond = condition.toLowerCase();
    if (cond.includes('sunny')) return '☀️';
    if (cond.includes('cloudy')) return '☁️';
    if (cond.includes('rainy')) return '🌧️';
    if (cond.includes('snowy')) return '❄️';
    if (cond.includes('stormy')) return '⛈️';
    return '🌤️';
  };

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <span style={styles.icon}>{getWeatherIcon(Condition)}</span>
        <div>
          <h3 style={styles.city}>{City}</h3>
          <p style={styles.condition}>{Condition}</p>
        </div>
      </div>
      <div>
        <p style={styles.temperature}>{Temperature}</p>
      </div>
    </div>
  );
};

// Export the component map
export default {
  weather: SimpleWeatherComponent,
};