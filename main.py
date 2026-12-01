import os
import logging
from maxbot import Bot, Dispatcher, types

logging.basicConfig(level=logging.INFO)

# Получаем токен
TOKEN = os.environ.get("BOT_TOKEN")
YOUR_USER_ID = 148893767

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message_created()
async def handle_message(event: types.MessageCreated):
    text = event.message.body.text.lower() if event.message.body.text else ""
    chat_id = event.message.recipient.chat_id
    
    # Проверяем вложение (контакт)
    if event.message.body.attachments:
        for att in event.message.body.attachments:
            if att.type == "contact":
                vcf = att.payload.vcf_info
                phone = ""
                for line in vcf.split("\n"):
                    if "TEL" in line:
                        phone = line.split(":")[-1].strip()
                        break
                if phone:
                    await bot.send_message(user_id=YOUR_USER_ID, text=f"🔔 Новая заявка! Телефон: +{phone}")
                    await event.message.answer("Спасибо! Я получил ваш номер и свяжусь с вами.")
                return

    # Проверяем текст (приветствие)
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
        await event.message.answer(
            "Здравствуйте! Мне нужна столешница.\n\nПожалуйста, нажмите кнопку ниже, чтобы поделиться номером.",
            attachments=keyboard
        )

if __name__ == "__main__":
    print("=== БОТ ЗАПУЩЕН (main.py) ===", flush=True)
    dp.run_polling(bot)
