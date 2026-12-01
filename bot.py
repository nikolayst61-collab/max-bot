            for update in updates:
                if update.get("update_type") != "message_created":
                    continue
                
                message = update.get("message", {})
                
                # Берем sender.user_id для личных диалогов
                sender = message.get("sender", {})
                target_id = sender.get("user_id") 
                
                if not target_id:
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
                            send_message(target_id, "Спасибо! Я свяжусь с вами.")
                        continue
                
                # 2. Проверка на приветствие
                if any(word in text for word in ["/start", "привет", "здравствуйте"]):
                    print(f"ПОЛУЧЕНО ПРИВЕТСТВИЕ ОТ {target_id}. Отправляем кнопку...", flush=True)
                    
                    keyboard = [{
                        "type": "inline_keyboard",
                        "payload": {
                            "buttons": [
                                [{"type": "request_contact", "text": "📱 Поделиться контактом"}]
                            ]
                        }
                    }]
                    
                    send_message(
                        target_id, 
                        "Здравствуйте! Мне нужна столешница. Пожалуйста, поделитесь номером.", 
                        attachments=keyboard
                    )
