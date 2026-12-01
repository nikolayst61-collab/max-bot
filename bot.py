import os
import requests
import urllib3

# Отключаем предупреждения о сертификатах
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- НАСТРОЙКИ ---
BOT_TOKEN = os.environ.get("BOT_TOKEN")
YOUR_USER_ID = 148893767
API_URL = "https://platform-api2.max.ru"

def send_message(user_id, text, attachments=None):
    payload = {"text": text}
    if attachments:
        payload["attachments"] = attachments
    requests.post(
        f"{API_URL}/messages",
        params={"user_id": user_id},
        headers={"Authorization": BOT_TOKEN},
        json=payload,
        verify=False
    )

def main():
    response = requests.get(
        f"{API_URL}/updates",
        headers={"Authorization": BOT_TOKEN},
        params={"limit": 100, "timeout": 0},
        verify=False
    )
    
    if response.status_code != 200:
        print("Ошибка получения обновлений")
        return

    updates = response.json().get("updates", [])
    
    for update in updates:
        if update.get("update_type") != "message_created":
            continue
        
        message = update.get("message", {})
        sender = message.get("sender", {})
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

if __name__ == "__main__":
    main()
