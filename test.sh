echo "Статус мониторинга памяти:"
crontab_content=$(crontab -l 2>/dev/null)

if echo "$crontab_content" | grep -q "memory_monitor.py"; then
    echo "✅ Активен"
    echo "$crontab_content" | grep "memory_monitor.py"
else
    echo "❌ Неактивен"
fi
