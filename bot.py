import os
import time
import requests
import urllib3

# Отключаем предупреждения о сертификатах
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- НАСТРОЙКИ ---
BOT_TOKEN = os.environ.get("BOT_TOKEN")
YOUR_USER_ID = 148893767
API_URL = "https://platform-api2.max.ru"
HEADERS = {"Authorization": BOT_TOKEN}

def send_message(user_id, text, attachments=None):
    payload = {"text": text}
    if attachments:
        payload["attachments"] = attachments
    try:
        requests.post(
            f"{API_URL}/messages",
            params={"user_id": user_id},
            headers=HEADERS,
            json=payload,
            verify=False
        )
    except Exception as e:
        print(f"Ошибка отправки: {e}")

def main():
    print("Бот запущен. Ожидание сообщений...")
    marker = None
    
    while True:
        try:
            params = {"limit": 100, "timeout": 30}
            if marker:
                params["marker"] = marker
            
            response = requests.get(
                f"{API_URL}/updates",
                headers=HEADERS,
                params=params,
                verify=False
            )
            
            if response.status_code != 200:
                print(f"Ошибка API: {response.status_code}")
                time.sleep(5)
                continue

            data = response.json()
            updates = data.get("updates", [])
            marker = data.get("marker")
            
            for update in updates:
                if update.get("update_type") != "message_created":
                    continue
                
                message = update.get("message", {})
                chat_id = message.get("recipient", {}).get("chat_id")
                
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
                            send_message(YOUR_USER_ID, f"🔔 Новая заявка! Телефон: +{phone}")
                            send_message(chat_id, "Спасибо! Я получил ваш номер и свяжусь с вами.")
                        continue
                
                text = message.get("body", {}).get("text", "").lower()
                if any(word in text for word in ["/start", "привет", "здравствуйте"]):
                    keyboard = [{
                        "type": "inline_keyboard",
                        "payload": {
                            "buttons": [[{
                                "type": "request_contact",
                                "text": "📱 Поделиться контактом"
                            }]]
                        }
                    }]
                    send_message(
                        chat_id,
                        "Здравствуйте! Мне нужна столешница.\n\nПожалуйста, нажмите кнопку ниже, чтобы поделиться номером телефона.",
                        attachments=keyboard
                    )
            
            time.sleep(1)
            
        except Exception as e:
            print(f"Ошибка в цикле: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
