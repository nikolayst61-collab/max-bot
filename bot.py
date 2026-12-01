import sys
import os
import time
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BOT_TOKEN = os.environ.get("BOT_TOKEN") or os.environ.get("MAX_BOT_TOKEN") or os.environ.get("MAX_TOKEN")
YOUR_USER_ID = 148893767
API_URL = "https://platform-api2.max.ru"

if not BOT_TOKEN:
    print("=== ОШИБКА: ТОКЕН НЕ НАЙДЕН ===", flush=True)
    sys.exit(1)
else:
    print(f"=== 1. ТОКЕН НАЙДЕН (начинается на {BOT_TOKEN[:5]}...) ===", flush=True)

def send_message(user_id, text, attachments=None):
    payload = {"text": text}
    if attachments:
        payload["attachments"] = attachments
    try:
        r = requests.post(
            f"{API_URL}/messages", 
            params={"user_id": user_id}, 
            headers={"Authorization": BOT_TOKEN}, 
            json=payload, 
            verify=False, 
            timeout=15
        )
        print(f"=== ОТПРАВКА {user_id}: СТАТУС {r.status_code} ===", flush=True)
        if r.status_code != 200:
            print(f"=== ОШИБКА MAX: {r.text} ===", flush=True)
    except Exception as e:
        print(f"=== ОШИБКА ОТПРАВКИ: {e} ===", flush=True)

def main():
    marker = None
    print("=== 2. БОТ НАЧАЛ ОЖИДАНИЕ СООБЩЕНИЙ ===", flush=True)
    
    while True:
        try:
            params = {"limit": 100, "timeout": 30}
            if marker:
                params["marker"] = marker
            
            response = requests.get(
                f"{API_URL}/updates", 
                headers={"Authorization": BOT_TOKEN}, 
                params=params, 
                verify=False, 
                timeout=40
            )
            
            if response.status_code != 200:
                print(f"ОШИБКА API: {response.status_code}", flush=True)
                time.sleep(5)
                continue

            data = response.json()
            updates = data.get("updates", [])
            marker = data.get("marker")
            
            for update in updates:
                if update.get("update_type") != "message_created":
                    continue
                
                message = update.get("message", {})
                
                # --- ГЛАВНОЕ ИСПРАВЛЕНИЕ: БЕРЕМ user_id ИЗ SENDER ---
                sender = message.get("sender", {})
                target_user_id = sender.get("user_id")
                
                if not target_user_id:
                    print("НЕ УДАЛОСЬ ПОЛУЧИТЬ user_id ОТПРАВИТЕЛЯ", flush=True)
                    continue
                
                text = message.get("body", {}).get("text", "").lower() if message.get("body", {}).get("text") else ""
                
                # 1. Проверка на контакт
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
                            send_message(YOUR_USER_ID, f"🔔 Новая заявка! Телефон: +{phone}")
                            send_message(target_user_id, "Спасибо! Я свяжусь с вами.")
                        continue
                
                # 2. Проверка на приветствие
                if any(word in text for word in ["/start", "привет", "здравствуйте"]):
                    print(f"ПОЛУЧЕНО ПРИВЕТСТВИЕ ОТ {target_user_id}. Отправляем кнопку...", flush=True)
                    
                    keyboard = [{
                        "type": "inline_keyboard",
                        "payload": {
                            "buttons": [
                                [{"type": "request_contact", "text": "📱 Поделиться контактом"}]
                            ]
                        }
                    }]
                    
                    send_message(
                        target_user_id, 
                        "Здравствуйте! Мне нужна столешница. Пожалуйста, поделитесь номером.", 
                        attachments=keyboard
                    )
            
            time.sleep(1)
            
        except requests.exceptions.Timeout:
            continue
        except Exception as e:
            print(f"КРИТИЧЕСКАЯ ОШИБКА: {e}", flush=True)
            time.sleep(5)

if __name__ == "__main__":
    main()
