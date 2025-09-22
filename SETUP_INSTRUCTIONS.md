# Инструкции по настройке

## Проблемы, которые нужно исправить:

### 1. TELEGRAM_CHAT_ID в .env файле

В файле `.env` указано неправильное значение:
```
TELEGRAM_CHAT_ID=nkoul_proxyapi_bot
```

**Нужно заменить на ID вашего чата!**

#### Как получить TELEGRAM_CHAT_ID:

1. **Способ 1 - через бота @userinfobot:**
   - Найдите в Telegram бота @userinfobot
   - Отправьте ему любое сообщение
   - Он ответит с вашим ID (например: `123456789`)

2. **Способ 2 - через @getidsbot:**
   - Найдите в Telegram бота @getidsbot
   - Отправьте ему любое сообщение
   - Он покажет ваш ID

3. **Способ 3 - через веб-версию:**
   - Откройте https://web.telegram.org
   - Войдите в свой аккаунт
   - ID будет в URL: `https://web.telegram.org/k/#-123456789`

### 2. Настройка мониторинга памяти

После исправления TELEGRAM_CHAT_ID выполните:

```bash
# Запустите скрипт настройки с правами root
sudo ./setup_cron.sh

# Проверьте статус
memory-monitor status

# Тестовый запуск
memory-monitor test
```

### 3. Проверка Docker Hub настроек

В проекте уже настроены правильные значения:
- **Пользователь Docker Hub:** `nkoul151`
- **Имя контейнера:** `nkoul_proxyapi_bot`

### 4. Сборка и отправка в Docker Hub

```bash
# Соберите и отправьте образ
./build-and-push.sh

# Или вручную
docker build -t nkoul151/nkoul_proxyapi_bot:latest .
docker push nkoul151/nkoul_proxyapi_bot:latest
```

### 5. Развертывание на сервер

```bash
# Развертывание на сервер "cloud"
./deploy_ssh.sh cloud root
```

## После исправления TELEGRAM_CHAT_ID:

1. Сохраните изменения в `.env`
2. Запустите `sudo ./setup_cron.sh`
3. Проверьте статус: `memory-monitor status`
4. Протестируйте: `memory-monitor test`
