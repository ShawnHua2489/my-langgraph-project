// Weather UI component for Gen UI pattern
// This component will be rendered in LangGraph Studio when weather data is emitted

import React from 'react';

// Define the props interface for the weather component
interface WeatherProps {
  City: string;
  Temperature: string;
  Condition: string;
  Humidity: string;
  WindSpeed: string;
  Unit: string;
}

const WeatherComponent: React.FC<WeatherProps> = (props) => {
  const { City, Temperature, Condition, Humidity, WindSpeed, Unit } = props;

  // Determine icon based on condition
  const getWeatherIcon = (condition: string) => {
    const conditionLower = condition.toLowerCase();
    if (conditionLower.includes('sunny')) return '☀️';
    if (conditionLower.includes('cloudy')) return '☁️';
    if (conditionLower.includes('rainy')) return '🌧️';
    if (conditionLower.includes('snowy')) return '❄️';
    if (conditionLower.includes('stormy')) return '⛈️';
    return '🌤️';
  };

  // Determine background color based on temperature
  const getTemperatureColor = (tempStr: string) => {
    const tempMatch = tempStr.match(/(-?\d+)/);
    if (!tempMatch) return 'bg-blue-50';

    const temp = parseInt(tempMatch[1]);
    if (temp <= 0) return 'bg-blue-100';
    if (temp <= 10) return 'bg-blue-50';
    if (temp <= 20) return 'bg-green-50';
    if (temp <= 30) return 'bg-yellow-50';
    return 'bg-red-50';
  };

  return (
    <div className={`p-4 rounded-lg shadow-md border ${getTemperatureColor(Temperature)}`}>
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center">
          <span className="text-3xl mr-2">{getWeatherIcon(Condition)}</span>
          <div>
            <h3 className="text-xl font-bold text-gray-800">{City}</h3>
            <p className="text-sm text-gray-600 capitalize">{Condition}</p>
          </div>
        </div>
        <div className="text-right">
          <div className="text-3xl font-bold text-gray-900">{Temperature}</div>
          <p className="text-sm text-gray-600">{Unit === 'celsius' ? 'Celsius' : 'Fahrenheit'}</p>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3 mt-3">
        <div className="bg-white/70 p-2 rounded">
          <div className="text-sm text-gray-600">Humidity</div>
          <div className="font-semibold">{Humidity}</div>
        </div>
        <div className="bg-white/70 p-2 rounded">
          <div className="text-sm text-gray-600">Wind Speed</div>
          <div className="font-semibold">{WindSpeed}</div>
        </div>
      </div>

      <div className="mt-4 pt-3 border-t border-gray-200">
        <div className="text-xs text-gray-500">
          Generated at: {new Date().toLocaleTimeString()}
        </div>
      </div>
    </div>
  );
};

// Export the component map
export default {
  weather: WeatherComponent,
};