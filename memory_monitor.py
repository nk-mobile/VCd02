#!/usr/bin/env python3
"""
Скрипт мониторинга памяти сервера
Отправляет уведомления в Telegram при низком количестве свободной памяти
"""

import os
import sys
import requests
import json
import subprocess
from datetime import datetime
from typing import Dict, List, Optional
from dotenv import load_dotenv
from datetime import datetime

# Get the current local date and time
current_datetime = datetime.now()
# Загружаем переменные окружения из .env файла
load_dotenv()

# Настройки
MEMORY_THRESHOLD_PERCENT = 10  # Порог использования памяти в процентах
MEMORY_THRESHOLD_GB = 1.0      # Минимальное количество свободной памяти в ГБ

class MemoryMonitor:
    def __init__(self):
        self.telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')  # ID чата для уведомлений
        
        if not self.telegram_token:
            raise ValueError("TELEGRAM_BOT_TOKEN не найден в переменных окружения")
        if not self.chat_id:
            raise ValueError("TELEGRAM_CHAT_ID не найден в переменных окружения")
    
    def get_memory_info(self) -> Dict:
        """Получает информацию о памяти системы"""
        try:
            # Читаем информацию о памяти из /proc/meminfo
            with open('/proc/meminfo', 'r') as f:
                meminfo = {}
                for line in f:
                    if ':' in line:
                        key, value = line.split(':', 1)
                        meminfo[key.strip()] = value.strip()
            
            # Извлекаем данные о памяти
            total_kb = int(meminfo['MemTotal'].split()[0])
            available_kb = int(meminfo['MemAvailable'].split()[0])
            used_kb = total_kb - available_kb
            
            total_gb = round(total_kb / (1024**2), 2)
            available_gb = round(available_kb / (1024**2), 2)
            used_gb = round(used_kb / (1024**2), 2)
            percent_used = round((used_kb / total_kb) * 100, 2)
            
            # Информация о swap
            swap_total_kb = int(meminfo['SwapTotal'].split()[0])
            swap_free_kb = int(meminfo['SwapFree'].split()[0])
            swap_used_kb = swap_total_kb - swap_free_kb
            
            swap_total_gb = round(swap_total_kb / (1024**2), 2)
            swap_used_gb = round(swap_used_kb / (1024**2), 2)
            swap_percent = round((swap_used_kb / swap_total_kb) * 100, 2) if swap_total_kb > 0 else 0
            
            return {
                'total_gb': total_gb,
                'available_gb': available_gb,
                'used_gb': used_gb,
                'percent_used': percent_used,
                'swap_total_gb': swap_total_gb,
                'swap_used_gb': swap_used_gb,
                'swap_percent': swap_percent
            }
        except Exception as e:
            print(f"Ошибка при получении информации о памяти: {e}")
            return {
                'total_gb': 0,
                'available_gb': 0,
                'used_gb': 0,
                'percent_used': 0,
                'swap_total_gb': 0,
                'swap_used_gb': 0,
                'swap_percent': 0
            }
    
    def get_disk_info(self) -> Dict:
        """Получает информацию о дисковом пространстве"""
        try:
            # Используем команду df для получения информации о диске
            result = subprocess.run(['df', '-B1', '/'], capture_output=True, text=True)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                if len(lines) >= 2:
                    parts = lines[1].split()
                    if len(parts) >= 4:
                        total_bytes = int(parts[1])
                        used_bytes = int(parts[2])
                        free_bytes = int(parts[3])
                        
                        total_gb = round(total_bytes / (1024**3), 2)
                        used_gb = round(used_bytes / (1024**3), 2)
                        free_gb = round(free_bytes / (1024**3), 2)
                        percent_used = round((used_bytes / total_bytes) * 100, 2)
                        
                        return {
                            'total_gb': total_gb,
                            'free_gb': free_gb,
                            'used_gb': used_gb,
                            'percent_used': percent_used
                        }
        except Exception as e:
            print(f"Ошибка при получении информации о диске: {e}")
        
        return {
            'total_gb': 0,
            'free_gb': 0,
            'used_gb': 0,
            'percent_used': 0
        }
    
    def get_cpu_info(self) -> Dict:
        """Получает информацию о CPU"""
        try:
            # Получаем load average
            load_avg = os.getloadavg() if hasattr(os, 'getloadavg') else [0, 0, 0]
            
            # Получаем количество CPU ядер
            cpu_count = 1
            try:
                with open('/proc/cpuinfo', 'r') as f:
                    cpu_count = len([line for line in f if line.startswith('processor')])
            except:
                pass
            
            # Получаем загрузку CPU из /proc/loadavg (упрощенная версия)
            cpu_percent = 0
            try:
                with open('/proc/loadavg', 'r') as f:
                    load_1min = float(f.read().split()[0])
                    cpu_percent = min(100, (load_1min / cpu_count) * 100) if cpu_count > 0 else 0
            except:
                pass
            
            return {
                'cpu_percent': round(cpu_percent, 1),
                'cpu_count': cpu_count,
                'load_avg_1min': load_avg[0],
                'load_avg_5min': load_avg[1],
                'load_avg_15min': load_avg[2]
            }
        except Exception as e:
            print(f"Ошибка при получении информации о CPU: {e}")
            return {
                'cpu_percent': 0,
                'cpu_count': 1,
                'load_avg_1min': 0,
                'load_avg_5min': 0,
                'load_avg_15min': 0
            }
    
    def should_alert(self, memory_info: Dict) -> bool:
        """Определяет, нужно ли отправлять уведомление"""
        # Проверяем процент использования памяти
        if memory_info['percent_used'] > MEMORY_THRESHOLD_PERCENT:
            return True
        
        # Проверяем абсолютное количество свободной памяти
        if memory_info['available_gb'] < MEMORY_THRESHOLD_GB:
            return True
        
        return False
    
    def format_alert_message(self, memory_info: Dict, disk_info: Dict, cpu_info: Dict) -> str:
        """Форматирует сообщение для отправки в Telegram"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Определяем уровень критичности
        if memory_info['percent_used'] > 95 or memory_info['available_gb'] < 0.5:
            emoji = "🚨"
            level = "КРИТИЧЕСКИЙ"
        elif memory_info['percent_used'] > 90 or memory_info['available_gb'] < 1.0:
            emoji = "⚠️"
            level = "ВЫСОКИЙ"
        else:
            emoji = "⚠️"
            level = "СРЕДНИЙ"
        
        message = f"{emoji} <b>Уведомление о памяти сервера</b>\n"
        message += f"📅 Время: {timestamp}\n"
        message += f"🔴 Уровень: {level}\n\n"
        
        message += f"<b>💾 Память:</b>\n"
        message += f"• Использовано: {memory_info['used_gb']:.1f} ГБ / {memory_info['total_gb']:.1f} ГБ ({memory_info['percent_used']:.1f}%)\n"
        message += f"• Свободно: {memory_info['available_gb']:.1f} ГБ\n"
        message += f"• Swap: {memory_info['swap_used_gb']:.1f} ГБ / {memory_info['swap_total_gb']:.1f} ГБ ({memory_info['swap_percent']:.1f}%)\n\n"
        
        message += f"<b>💽 Диск:</b>\n"
        message += f"• Использовано: {disk_info['used_gb']:.1f} ГБ / {disk_info['total_gb']:.1f} ГБ ({disk_info['percent_used']:.1f}%)\n"
        message += f"• Свободно: {disk_info['free_gb']:.1f} ГБ\n\n"
        
        message += f"<b>🖥️ CPU:</b>\n"
        message += f"• Загрузка: {cpu_info['cpu_percent']:.1f}%\n"
        message += f"• Load Average: {cpu_info['load_avg_1min']:.2f} / {cpu_info['load_avg_5min']:.2f} / {cpu_info['load_avg_15min']:.2f}\n"
        
        return message
    
    def send_telegram_alert(self, message: str) -> bool:
        """Отправляет уведомление в Telegram"""
        url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
        
        data = {
            'chat_id': self.chat_id,
            'text': message,
            'parse_mode': 'HTML',
            'disable_web_page_preview': True
        }
        
        try:
            response = requests.post(url, data=data, timeout=10)
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Ошибка отправки в Telegram: {e}")
            return False
    
    
    def run_check(self) -> bool:
        """Выполняет проверку и отправляет уведомления при необходимости"""
        try:
            # Получаем информацию о системе
            memory_info = self.get_memory_info()
            disk_info = self.get_disk_info()
            cpu_info = self.get_cpu_info()
            
            # Проверяем, нужно ли отправлять уведомление
            if self.should_alert(memory_info):
                message = self.format_alert_message(memory_info, disk_info, cpu_info)
                return self.send_telegram_alert(message)
            else:
                print(f"Память в норме: {memory_info['available_gb']:.1f} ГБ свободно ({memory_info['percent_used']:.1f}% использовано)")
                return True
                
        except Exception as e:
            print(f"Ошибка при проверке памяти: {e}")
            return False

def main():
    """Основная функция"""
    try:
        monitor = MemoryMonitor()
        success = monitor.run_check()
        
        if success:
            print(f"{current_datetime} Проверка памяти завершена успешно")
            sys.exit(0)
        else:
            print(f"{current_datetime} Ошибка при проверке памяти")
            sys.exit(1)
            
    except Exception as e:
        print(f"{current_datetime} Критическая ошибка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
