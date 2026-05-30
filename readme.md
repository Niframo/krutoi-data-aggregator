# Krutoi Data Aggregator

## Описание
Krutoi Data Aggregator - это крутой оч инструмент для получения погодных данных из REST API, сохранения их в базу данных SQLite и генерации аналитических отчётов с визуализацией

## Возможности
- Интеграция с REST API Open-Meteo
- Хранение данных в SQLite
- Автоматический расчёт метрик
- Визуализация данных с помощью matplotlib
- Механизм кэширования для работы без интернета

## Установка

1. Создание виртуального окружения:
```bash
python -m venv venv
```

2. Активация виртуального окружения:
```bash
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

3. Установка зависимостей:
```bash
pip install -r requirements.txt
```

## Использовавние
Запуск агрегатора:
```bash
python krutoi_aggregator.py
```

## Результат работы
- Файл базы данных: krutoi_weather.db
- Визуализация: krutoi_weather_analysis.png
- Консольный отчёт с ключевыми метриками