import sys
import os
import time
import requests
import urllib3

# Отключаем предупреждения о сертификатах
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- НАСТРОЙКИ ---
# Берем токен из переменных Bothost
BOT_TOKEN = os.environ.get("BOT_TOKEN") or os.environ.get("MAX_BOT_TOKEN") or os.environ.get("MAX_TOKEN")

YOUR_USER_ID = 148893767
API_URL = "https://platform-api2.max.ru"

if not BOT_TOKEN:
    print("=== ОШИБКА: ТОКЕН НЕ НАЙДЕН В ПЕРЕМЕННЫХ ===", flush=True)
    sys.exit(1)
else:
    print(f"=== 1. ТОКЕН НАЙДЕН (начинается на {BOT_TOKEN[:5]}...) ===", flush=True)
    
    # --- ОТПРАВЛЯЕМ ТЕСТОВОЕ СООБЩЕНИЕ ПРИ ЗАПУСКЕ ---
    print("=== 2. ОТПРАВКА ТЕСТОВОГО СООБЩЕНИЯ... ===", flush=True)
    try:
        test_response = requests.post(
            f"{API_URL}/messages", 
            params={"user_id": YOUR_USER_ID}, 
            headers={"Authorization": BOT_TOKEN}, 
            json={"text": "🚀 Бот успешно запущен на Bothost!"}, 
            verify=False,
            timeout=15
        )
        print(f"=== 3. ОТВЕТ ОТ MAX: {test_response.status_code} ===", flush=True)
    except Exception as e:
        print(f"=== ОШИБКА ОТПРАВКИ: {e} ===", flush=True)


def main():
    marker = None
    print("=== 4. БОТ НАЧАЛ ОЖИДАНИЕ СООБЩЕНИЙ ===", flush=True)
    
    while True:
        try:
            params = {"limit": 100, "timeout": 30}
            if marker:
                params["marker"] = marker
            
            # Запрос к API MAX
            response = requests.get(
                f"{API_URL}/updates", 
                headers={"Authorization": BOT_TOKEN}, 
                params=params, 
                verify=False, 
                timeout=40
            )
            
            if response.status_code != 200:
                print(f"ОШИБКА API: Статус {response.status_code} - {response.text}", flush=True)
                time.sleep(5)
                continue

            data = response.json()
            updates = data.get("updates", [])
            marker = data.get("marker")
            
            if updates:
                print(f"ПОЛУЧЕНО СООБЩЕНИЙ: {len(updates)}", flush=True)
            
            for update in updates:
                if update.get("update_type") != "message_created":
                    continue
                
                message = update.get("message", {})
                chat_id = message.get("recipient", {}).get("chat_id")
                text = message.get("body", {}).get("text", "").lower() if message.get("body", {}).get("text") else ""
                
                # Проверка на контакт
                attachments = message.get("body", {}).get("attachments", [])
                for att in attachments:
                    if att.get("type") == "contact":
                        vcf = att.get("payload", {}).get("vcf_info", "")
                        phone = ""
                        for line in vcf.split("\n"):
                            if "TEL" in line:
                                phone = line.split(":")[-1].strip()
                                break
                        if phone:
                            print(f"ПОЛУЧЕН КОНТАКТ: {phone}", flush=True)
                            # Отправляем вам
                            requests.post(f"{API_URL}/messages", params={"user_id": YOUR_USER_ID}, headers={"Authorization": BOT_TOKEN}, json={"text": f"🔔 Новая заявка! Телефон: +{phone}"}, verify=False)
                            # Отвечаем клиенту
                            requests.post(f"{API_URL}/messages", params={"user_id": chat_id}, headers={"Authorization": BOT_TOKEN}, json={"text": "Спасибо! Я свяжусь с вами."}, verify=False)
                        continue
                
                # Проверка на приветствие
                if any(word in text for word in ["/start", "привет", "здравствуйте"]):
                    print(f"ПОЛУЧЕНО ПРИВЕТСТВИЕ от {chat_id}", flush=True)
                    keyboard = [{
                        "type": "inline_keyboard",
                        "payload": {
                            "buttons": [[{
                                "type": "request_contact",
                                "text": "📱 Поделиться контактом"
                            }]]
                        }
                    }]
                    requests.post(
                        f"{API_URL}/messages", 
                        params={"user_id": chat_id}, 
                        headers={"Authorization": BOT_TOKEN}, 
                        json={"text": "Здравствуйте! Мне нужна столешница. Пожалуйста, поделитесь номером.", "attachments": keyboard}, 
                        verify=False
                    )
            
            time.sleep(1)
            
        except requests.exceptions.Timeout:
            continue
        except Exception as e:
            print(f"КРИТИЧЕСКАЯ ОШИБКА В ЦИКЛЕ: {e}", flush=True)
            time.sleep(5)

if __name__ == "__main__":
    main()
