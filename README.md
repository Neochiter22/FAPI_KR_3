# FAPI_KR_3

Контрольная работа №3 по дисциплине **«Технологии разработки серверных приложений»**.

Проект выполнен на **FastAPI**.  
Каждое задание находится в отдельной папке и запускается отдельно.

## Структура проекта

```text
FAPI_KR_3/
├── 6.1
├── 6.2
├── 6.3
├── 6.4
├── 6.5
├── 7.1
├── 8.1
├── 8.2
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## Установка зависимостей

Перед запуском рекомендуется создать виртуальное окружение:

```bash
python -m venv .venv
```

Активация на Windows PowerShell:

```bash
.\.venv\Scripts\Activate.ps1
```

Установка зависимостей:

```bash
python -m pip install fastapi uvicorn passlib[bcrypt] PyJWT python-dotenv
```

## Переменные окружения

Для задания **6.3** используется файл `.env.example`.

Пример:

```env
MODE=DEV
DOCS_USER=admin
DOCS_PASSWORD=admin123
```

Файл `.env` не должен публиковаться в репозитории.

## Запуск заданий

Каждое задание запускается из своей папки.

### Задание 6.1

```bash
cd 6.1
python -m uvicorn main:app --reload
```

Проверка:

```bash
curl -u admin:password123 http://127.0.0.1:8000/login
```

Ожидаемый ответ:

```json
{
  "message": "You got my secret, welcome"
}
```

---

### Задание 6.2

```bash
cd 6.2
python -m uvicorn main:app --reload
```

Регистрация:

```bash
curl -X POST http://127.0.0.1:8000/register ^
-H "Content-Type: application/json" ^
-d "{\"username\":\"user1\",\"password\":\"correctpass\"}"
```

Логин:

```bash
curl -u user1:correctpass http://127.0.0.1:8000/login
```

Ожидаемый ответ:

```json
{
  "message": "Welcome, user1!"
}
```

---

### Задание 6.3

```bash
cd 6.3
python -m uvicorn main:app --reload
```

В режиме `DEV` документация защищена Basic Auth.

Проверка:

```bash
curl -u admin:admin123 http://127.0.0.1:8000/docs
```

Документация:

```text
http://127.0.0.1:8000/docs
```

---

### Задание 6.4

```bash
cd 6.4
python -m uvicorn main:app --reload
```

Логин:

```bash
curl -X POST http://127.0.0.1:8000/login ^
-H "Content-Type: application/json" ^
-d "{\"username\":\"john_doe\",\"password\":\"securepassword123\"}"
```

После получения токена защищённый маршрут проверяется так:

```bash
curl http://127.0.0.1:8000/protected_resource ^
-H "Authorization: Bearer YOUR_TOKEN"
```

---

### Задание 6.5

```bash
cd 6.5
python -m uvicorn main:app --reload
```

Регистрация:

```bash
curl -X POST http://127.0.0.1:8000/register ^
-H "Content-Type: application/json" ^
-d "{\"username\":\"alice\",\"password\":\"qwerty123\"}"
```

Логин:

```bash
curl -X POST http://127.0.0.1:8000/login ^
-H "Content-Type: application/json" ^
-d "{\"username\":\"alice\",\"password\":\"qwerty123\"}"
```

Проверка защищённого ресурса:

```bash
curl http://127.0.0.1:8000/protected_resource ^
-H "Authorization: Bearer YOUR_TOKEN"
```

---

### Задание 7.1

```bash
cd 7.1
python -m uvicorn main:app --reload
```

Пример регистрации администратора:

```bash
curl -X POST http://127.0.0.1:8000/register ^
-H "Content-Type: application/json" ^
-d "{\"username\":\"admin1\",\"password\":\"12345\",\"role\":\"admin\"}"
```

Пример регистрации пользователя:

```bash
curl -X POST http://127.0.0.1:8000/register ^
-H "Content-Type: application/json" ^
-d "{\"username\":\"user1\",\"password\":\"12345\",\"role\":\"user\"}"
```

После логина нужно использовать JWT-токен:

```bash
curl http://127.0.0.1:8000/protected_resource ^
-H "Authorization: Bearer YOUR_TOKEN"
```

---

### Задание 8.1

```bash
cd 8.1
python -m uvicorn main:app --reload
```

Регистрация пользователя в SQLite:

```bash
curl -X POST http://127.0.0.1:8000/register ^
-H "Content-Type: application/json" ^
-d "{\"username\":\"test_user\",\"password\":\"12345\"}"
```

Ожидаемый ответ:

```json
{
  "message": "User registered successfully!"
}
```

---

### Задание 8.2

```bash
cd 8.2
python -m uvicorn main:app --reload
```

Создание Todo:

```bash
curl -X POST http://127.0.0.1:8000/todos ^
-H "Content-Type: application/json" ^
-d "{\"title\":\"Buy groceries\",\"description\":\"Milk, eggs, bread\"}"
```

Получение Todo:

```bash
curl http://127.0.0.1:8000/todos/1
```

Обновление Todo:

```bash
curl -X PUT http://127.0.0.1:8000/todos/1 ^
-H "Content-Type: application/json" ^
-d "{\"title\":\"Buy groceries\",\"description\":\"Milk, eggs, bread and cheese\",\"completed\":true}"
```

Удаление Todo:

```bash
curl -X DELETE http://127.0.0.1:8000/todos/1
```

## Проверка через Swagger

Для большинства заданий можно открыть Swagger UI:

```text
http://127.0.0.1:8000/docs
```

И проверить эндпоинты через кнопку **Try it out**.

## Примечание

Если одно задание уже запущено, перед запуском следующего нужно остановить сервер:

```bash
Ctrl + C
```

После этого перейти в другую папку и снова выполнить:

```bash
python -m uvicorn main:app --reload
```