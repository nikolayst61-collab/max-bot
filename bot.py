import os
import time
import requests
import urllib3

# Отключаем предупреждения
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- НАСТРОЙКИ ---
# Пробуем взять токен из любой переменной, которую создал Bothost
BOT_TOKEN = os.environ.get("BOT_TOKEN") or os.environ.get("MAX_BOT_TOKEN") or os.environ.get("MAX_TOKEN")
YOUR_USER_ID = 148893767
API_URL = "https://platform-api2.max.ru"

if not BOT_TOKEN:
    print("ОШИБКА: Токен не найден в переменных окружения!")
else:
    print("=== БОТ ЗАПУЩЕН ===")
    print(f"Токен найден (начинается на {BOT_TOKEN[:5]}...)")

def main():
    marker = None
    while True:
        try:
            params = {"limit": 100, "timeout": 30}
            if marker:
                params["marker"] = marker
            
            # Делаем запрос к API
            response = requests.get(
                f"{API_URL}/updates", 
                headers={"Authorization": BOT_TOKEN}, 
                params=params, 
                verify=False, 
                timeout=40
            )
            
            if response.status_code != 200:
                print(f"Ошибка API: {response.status_code}")
                time.sleep(5)
                continue

            data = response.json()
            updates = data.get("updates", [])
            marker = data.get("marker")
            
            if updates:
                print(f"Получено обновлений: {len(updates)}")
            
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
                            print(f"Получен контакт: {phone}")
                            requests.post(f"{API_URL}/messages", params={"user_id": YOUR_USER_ID}, headers={"Authorization": BOT_TOKEN}, json={"text": f"🔔 Новая заявка! Телефон: +{phone}"}, verify=False)
                            requests.post(f"{API_URL}/messages", params={"user_id": chat_id}, headers={"Authorization": BOT_TOKEN}, json={"text": "Спасибо! Я свяжусь с вами."}, verify=False)
                        continue
                
                # Проверка на приветствие
                if any(word in text for word in ["/start", "привет", "здравствуйте"]):
                    print(f"Получено приветствие от {chat_id}")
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
            print(f"Ошибка: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
