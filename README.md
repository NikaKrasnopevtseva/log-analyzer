# Log Analyzer


Инструмент для анализа access-логов Nginx/Apache.  
Обрабатывает файлы **размером более 1 ГБ** без загрузки в память.

## Возможности

-  **Потоковая обработка** — читает файл построчно, не загружает целиком в память
-  **Фильтрация по дате** — анализ за конкретный период (--from, --to)
-  **Топ-10 метрики** — IP, URL, коды ответов, HTTP методы
-  **Статистика ошибок** — URL, на которых чаще всего падает сервер 
-  **Два формата вывода** — таблица или JSON

## Установка


### Клонируем репозиторий
```
git clone https://github.com/NikaKrasnopevtseva/log-analyzer
cd log-analyzer
```

## Запуск без docker
### Создаём виртуальное окружение 
```
python -m venv venv
```

### Активируем его
### Windows:
```
venv\Scripts\activate
```
### Mac/Linux:
```
source venv/bin/activate
```
### Базовый анализ
```
python log_analyzer.py --log access.log
```
### Топ-20 результатов
```
python log_analyzer.py --log access.log --top 20
```
### Фильтр по дате (только за 22 января 2024)
```
python log_analyzer.py --log access.log --from 2024-01-22 --to 2024-01-22
```
### Сохранить результат в JSON
```
python log_analyzer.py --log access.log --format json --output report.json
```
### Получить JSON-вывод в консоль
```
python log_analyzer.py --log access.log --format json
```

## Запуск с docker

### Собрать образ
docker build -t log-analyzer .

### Запустить анализ (логи должны быть в папке logs/)
docker run --rm -v ${PWD}/logs:/data log-analyzer --log /data/access.log

### С фильтром по дате
docker run --rm -v ${PWD}/logs:/data log-analyzer --log /data/access.log --from 2024-01-22 --to 2024-01-22

### JSON вывод
docker run --rm -v ${PWD}/logs:/data log-analyzer --log /data/access.log --format json

## Запуск с Docker Compose

### Запуск с настройками из docker-compose.yml
docker-compose up

### Запуск с другим лог-файлом
docker-compose run --rm analyzer --log /data/example.log --top 20


## Формат входного лога
Скрипт ожидает стандартный combined log format Nginx/Apache:
127.0.0.1 - - [22/Jan/2024:12:34:56 +0000] "GET /index.html HTTP/1.1" 200 1024 "-" "Mozilla/5.0"

## Пример вывода
```
Log analysis:

 Basic Statistics:
   Total requests:    51,462
   Unique IPs:        2,660
   Total bandwidth:   32367.40 MB
   Error rate:        65.91%

 Time range:
   From: 2015-05-17T08:05:00+00:00
   To:   2015-06-04T07:06:52+00:00

 HTTP Methods:
   GET            51,379
   HEAD               83

 Status Codes:
   ok 200         4,028
   ok 206           186
   ok 304        13,330
   warning️ 403            38
   warning️ 404        33,876
   warning️ 416             4

 Top 10 IPs:
    1. 216.46.173.126            2,350 requests
    2. 180.179.174.219           1,720 requests
    3. 204.77.168.241            1,439 requests
    4. 65.39.197.164             1,365 requests
    5. 80.91.33.133              1,202 requests
    6. 84.208.15.12              1,120 requests
    7. 74.125.60.158             1,084 requests
    8. 119.252.76.162            1,064 requests
    9. 79.136.114.202              628 requests
   10. 54.207.57.55                532 requests

 Top 10 URLs:
    1. /downloads/product_1                                   30,285
    2. /downloads/product_2                                   21,104
    3. /downloads/product_3                                       73

 Top error URLs:
    1. /downloads/product_1                                   20,797 errors
    2. /downloads/product_2                                   13,121 errors
    ```