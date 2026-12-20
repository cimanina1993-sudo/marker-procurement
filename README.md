\# Маркер-закупка (вариант 18)



Учебный проект ПМ.02 «Осуществление интеграции программных модулей».

Вариант 18: «Сводная закупка для учебных кабинетов. Закупка маркеров».



\## Архитектура



\- `client\_a/` — клиент «Заявки учебных кабинетов» (роль: ответственный за кабинет)

\- `client\_b/` — клиент «План закупок» (роль: снабженец, заведующий хозяйством)

\- `client\_c/` — клиент «Приёмка и выдача» (роль: заведующий складом)

\- `api/` — HTTP API (FastAPI), единственный, кто обращается к БД

\- `database/` — схема, миграции, seed

\- `tests/` — автоматические проверки

\- `evidence/` — снимки БД, журналы, протоколы (K2, K3, K4)



Только сервис API обращается к общей БД. Клиенты ходят только по HTTP.



\## Запуск



\### 1. Установка зависимостей



&#x20;   python -m venv venv

&#x20;   venv\\Scripts\\activate      (Windows)

&#x20;   source venv/bin/activate   (macOS/Linux)

&#x20;   pip install -r requirements.txt



\### 2. Инициализация БД и справочников



&#x20;   python -c "from api.db import init\_db; init\_db()"

&#x20;   python -c "import sqlite3; c=sqlite3.connect('procurement.db'); c.execute(\\"INSERT OR IGNORE INTO rooms VALUES ('101','Каб. 101'),('102','Каб. 102')\\"); c.execute(\\"INSERT OR IGNORE INTO products VALUES ('P1',20,90)\\"); c.commit()"



\### 3. Запуск API



&#x20;   uvicorn api.main:app --port 8000



\### 4. Запуск клиентов (в отдельных терминалах)



&#x20;   python client\_a/run\_a.py

&#x20;   python client\_b/run\_b.py

&#x20;   python client\_c/run\_c.py



\## Тесты



&#x20;   pytest tests/ -v



\## Сценарий П-01 (первая приёмка)



1\. В A создайте Q1 (кабинет 101, P1, 3 шт)

2\. В A создайте Q2 (кабинет 102, P1, 3 шт)

3\. В B нажмите «Обновить свод» → P1, 6 шт, 2 заявки

4\. В B введите код заказа `ORD-1`, нажмите «Подтвердить» → сумма 90 (одна коробка)

5\. В B снова «Обновить свод» → пусто (заявки получили статус `included`, повторное включение заблокировано)



\## Миграция V2



&#x20;   cp procurement.db procurement\_v1\_backup.db

&#x20;   python -c "import sqlite3; c=sqlite3.connect('procurement.db'); c.executescript(open('database/migrations/0002\_v2\_delivery\_and\_stock.sql').read()); c.commit()"



\## Сброс



Удалите `procurement.db` и повторите шаги 2–3.

