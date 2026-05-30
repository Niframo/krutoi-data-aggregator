import sqlite3
import requests
import json
from datetime import datetime
import matplotlib.pyplot as plt
import numpy as np

# Конфигурация
API_URL = "https://api.open-meteo.com/v1/forecast"
PARAMS = {
    "latitude": 55.75,
    "longitude": 37.62,
    "daily": "temperature_2m_max,temperature_2m_min",
    "timezone": "Europe/Moscow",
    "past_days": 7
}
DB_NAME = "krutoi_weather.db"

class KrutoiDataAggregator:
    def __init__(self, db_name=DB_NAME):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """Создание таблицы в SQLite"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weather_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT UNIQUE,
                temp_max REAL,
                temp_min REAL
            )
        ''')
        
        conn.commit()
        conn.close()
        print("Krutoi Data Aggregator: База данных успешно инициализирована")
    
    def fetch_weather_data(self):
        """GET-запрос к API Open-Meteo"""
        try:
            print(f"Krutoi Data Aggregator: Выполняется запрос к API: {API_URL}")
            response = requests.get(API_URL, params=PARAMS)
            response.raise_for_status()
            
            data = response.json()
            print("Krutoi Data Aggregator: Данные успешно получены")
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"Krutoi Data Aggregator: Ошибка при запросе к API: {e}")
            return None
    
    def save_to_database(self, weather_data):
        """Сохранение данных в базу SQLite"""
        if not weather_data:
            print("Krutoi Data Aggregator: Нет данных для сохранения")
            return False
        
        daily = weather_data.get('daily', {})
        dates = daily.get('time', [])
        max_temps = daily.get('temperature_2m_max', [])
        min_temps = daily.get('temperature_2m_min', [])
        
        dates = dates[:7]
        max_temps = max_temps[:7]
        min_temps = min_temps[:7]
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        records_saved = 0
        for date, temp_max, temp_min in zip(dates, max_temps, min_temps):
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO weather_log (date, temp_max, temp_min)
                    VALUES (?, ?, ?)
                ''', (date, temp_max, temp_min))
                records_saved += 1
            except Exception as e:
                print(f"Krutoi Data Aggregator: Ошибка при сохранении даты {date}: {e}")
        
        conn.commit()
        conn.close()
        print(f"Krutoi Data Aggregator: Сохранено {records_saved} записей в базу данных")
        return True
    
    def calculate_metrics(self):
        """Расчёт метрик на основе данных из БД"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('SELECT date, temp_max, temp_min FROM weather_log ORDER BY date')
        rows = cursor.fetchall()
        conn.close()
        
        if not rows:
            print("Krutoi Data Aggregator: Нет данных в базе")
            return None
        
        dates = [row[0] for row in rows]
        max_temps = [row[1] for row in rows]
        min_temps = [row[2] for row in rows]
        
        avg_max_temp = np.mean(max_temps)
        avg_min_temp = np.mean(min_temps)
        
        warmest_idx = np.argmax(max_temps)
        warmest_date = dates[warmest_idx]
        warmest_temp = max_temps[warmest_idx]
        
        coldest_idx = np.argmin(min_temps)
        coldest_date = dates[coldest_idx]
        coldest_temp = min_temps[coldest_idx]
        
        temp_range = max(max_temps) - min(min_temps)
        
        metrics = {
            'avg_max_temp': avg_max_temp,
            'avg_min_temp': avg_min_temp,
            'warmest_day': {'date': warmest_date, 'temp': warmest_temp},
            'coldest_day': {'date': coldest_date, 'temp': coldest_temp},
            'temp_range': temp_range,
            'all_dates': dates,
            'all_max_temps': max_temps,
            'all_min_temps': min_temps
        }
        
        return metrics
    
    def display_metrics(self, metrics):
        """Вывод метрик в консоль"""
        print("\n" + "="*60)
        print("KRUTOI DATA AGGREGATOR - АНАЛИТИЧЕСКИЙ ОТЧЁТ")
        print("="*60)
        print(f"Период: {metrics['all_dates'][0]} - {metrics['all_dates'][-1]}")
        print(f"Средняя максимальная температура: {metrics['avg_max_temp']:.1f} °C")
        print(f"Средняя минимальная температура: {metrics['avg_min_temp']:.1f} °C")
        print(f"Самый тёплый день: {metrics['warmest_day']['date']} ({metrics['warmest_day']['temp']} °C)")
        print(f"Самый холодный день: {metrics['coldest_day']['date']} ({metrics['coldest_day']['temp']} °C)")
        print(f"Размах температур: {metrics['temp_range']:.1f} °C")
        print("="*60)
    
    def visualize_data(self, metrics):
        """Визуализация данных"""
        dates = metrics['all_dates']
        max_temps = metrics['all_max_temps']
        min_temps = metrics['all_min_temps']
        
        plt.figure(figsize=(12, 6))
        
        x = np.arange(len(dates))
        width = 0.35
        
        bars1 = plt.bar(x - width/2, max_temps, width, label='Макс. температура', color='salmon', alpha=0.8)
        bars2 = plt.bar(x + width/2, min_temps, width, label='Мин. температура', color='skyblue', alpha=0.8)
        
        z_max = np.polyfit(x, max_temps, 1)
        p_max = np.poly1d(z_max)
        plt.plot(x, p_max(x), "r--", alpha=0.8, label='Тренд макс. температуры', linewidth=2)
        
        for i, (max_val, min_val) in enumerate(zip(max_temps, min_temps)):
            plt.text(i - width/2, max_val + 0.3, f'{max_val:.1f}°C', ha='center', va='bottom', fontsize=9)
            plt.text(i + width/2, min_val + 0.3, f'{min_val:.1f}°C', ha='center', va='bottom', fontsize=9)
        
        plt.xlabel('Дата', fontsize=12)
        plt.ylabel('Температура (°C)', fontsize=12)
        plt.title('Krutoi Data Aggregator - Прогноз погоды в Москве (последние 7 дней)', fontsize=14, fontweight='bold')
        plt.xticks(x, dates, rotation=45)
        plt.legend(loc='upper right')
        plt.grid(axis='y', alpha=0.3)
        
        textstr = f'Метрики Krutoi Data Aggregator:\nСр. макс: {metrics["avg_max_temp"]:.1f}°C\nСр. мин: {metrics["avg_min_temp"]:.1f}°C\nРазмах: {metrics["temp_range"]:.1f}°C'
        props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
        plt.text(0.02, 0.98, textstr, transform=plt.gca().transAxes, fontsize=10,
                verticalalignment='top', bbox=props)
        
        plt.tight_layout()
        plt.savefig('krutoi_weather_analysis.png', dpi=150, bbox_inches='tight')
        plt.show()
        print("\nKrutoi Data Aggregator: График сохранён как 'krutoi_weather_analysis.png'")

def main():
    """Главная функция"""
    print("="*60)
    print("KRUTOI DATA AGGREGATOR v1.0")
    print("="*60)
    
    aggregator = KrutoiDataAggregator()
    
    weather_data = aggregator.fetch_weather_data()
    
    if weather_data:
        aggregator.save_to_database(weather_data)
        
        metrics = aggregator.calculate_metrics()
        
        if metrics:
            aggregator.display_metrics(metrics)
            aggregator.visualize_data(metrics)
    else:
        print("\nKrutoi Data Aggregator: Попытка загрузить данные из кэша...")
        metrics = aggregator.calculate_metrics()
        if metrics:
            aggregator.display_metrics(metrics)
            aggregator.visualize_data(metrics)
        else:
            print("Krutoi Data Aggregator: Нет доступных данных для анализа")
    
    print("\nKrutoi Data Aggregator: Выполнение завершено")

if __name__ == "__main__":
    main()