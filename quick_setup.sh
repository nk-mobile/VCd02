#!/bin/bash

# Быстрая настройка проекта
# Использование: ./quick_setup.sh [your_chat_id]

set -e

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Функции для вывода сообщений
log() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

# Получаем ID чата
CHAT_ID=${1:-""}

if [ -z "$CHAT_ID" ]; then
    error "Не указан TELEGRAM_CHAT_ID"
    echo "Использование: ./quick_setup.sh [your_chat_id]"
    echo ""
    echo "Как получить TELEGRAM_CHAT_ID:"
    echo "1. Найдите в Telegram бота @userinfobot"
    echo "2. Отправьте ему любое сообщение"
    echo "3. Он ответит с вашим ID (например: 123456789)"
    echo "4. Используйте этот ID: ./quick_setup.sh 123456789"
    exit 1
fi

log "Настройка проекта с TELEGRAM_CHAT_ID=$CHAT_ID"

# Проверяем наличие .env файла
if [ ! -f ".env" ]; then
    error "Файл .env не найден!"
    echo "Скопируйте env_example.txt в .env и настройте токены"
    exit 1
fi

# Обновляем TELEGRAM_CHAT_ID в .env
log "Обновление TELEGRAM_CHAT_ID в .env файле..."
sed -i "s/TELEGRAM_CHAT_ID=.*/TELEGRAM_CHAT_ID=$CHAT_ID/" .env

# Проверяем, что изменения применились
if grep -q "TELEGRAM_CHAT_ID=$CHAT_ID" .env; then
    log "TELEGRAM_CHAT_ID успешно обновлен"
else
    error "Не удалось обновить TELEGRAM_CHAT_ID"
    exit 1
fi

# Тестируем memory_monitor.py
log "Тестирование memory_monitor.py..."
if python memory_monitor.py; then
    log "memory_monitor.py работает корректно"
else
    error "Ошибка в memory_monitor.py"
    exit 1
fi

# Настраиваем Cron (требует sudo)
log "Настройка мониторинга памяти..."
if sudo ./setup_cron.sh; then
    log "Мониторинг памяти настроен"
else
    warn "Не удалось настроить мониторинг памяти (требуются права root)"
    echo "Запустите вручную: sudo ./setup_cron.sh"
fi

# Проверяем статус
log "Проверка статуса..."
if command -v memory-monitor &> /dev/null; then
    memory-monitor status
else
    warn "Команда memory-monitor не найдена"
fi

log "Настройка завершена!"
info "Следующие шаги:"
info "1. Проверьте статус: memory-monitor status"
info "2. Тестовый запуск: memory-monitor test"
info "3. Сборка Docker: ./build-and-push.sh"
info "4. Развертывание: ./deploy_ssh.sh cloud root"
