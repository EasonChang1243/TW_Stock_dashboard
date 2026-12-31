import os
import sys
import json
import requests
from dotenv import load_dotenv

# 1. Configuration
LINE_BROADCAST = 1  # 0: Test (Push to single ID), 1: Production (Broadcast to ALL)

def send_line_message():
    load_dotenv()
    
    line_token = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
    line_user_id = os.getenv("LINE_USER_ID")
    dashboard_url = "https://easonchang1243.github.io/TW_Stock_dashboard/"
    
    if not line_token or not line_user_id:
        print("Error: LINE_CHANNEL_ACCESS_TOKEN or LINE_USER_ID not found in .env")
        sys.exit(1)

    # 2. Load Stock Data & AI Analysis and verify dates match
    try:
        with open('data/data.json', 'r', encoding='utf-8') as f:
            stock_data = json.load(f)
            data_date = stock_data.get("metadata", {}).get("update_date")
    except Exception as e:
        print(f"Error loading data.json: {e}")
        sys.exit(1)

    try:
        with open('data/ai_analysis.json', 'r', encoding='utf-8') as f:
            ai_data = json.load(f)
            analysis_text = ai_data.get("analysis", "今日無分析數據。")
            update_time = ai_data.get("update_time")
    except Exception as e:
        print(f"Error loading ai_analysis.json: {e}")
        sys.exit(1)

    if not data_date or not update_time or update_time != data_date:
        print(
            f"Error: Date mismatch between ai_analysis.json ({update_time}) "
            f"and data.json ({data_date}). Skipping LINE report to avoid sending stale analysis."
        )
        sys.exit(1)

    # 3. Construct Message
    message_content = f"📢 【股市名嘴每日點評】 ({update_time})\n\n"
    message_content += f"🔗 儀表板連結：{dashboard_url}\n\n"
    message_content += "--------------------\n"
    message_content += analysis_text

    # LINE Messaging API has a 2000 character limit per text message.
    # Our AI analysis is max 400 words (~1000-1500 chars), so it should fit.
    if len(message_content) > 2000:
        message_content = message_content[:1997] + "..."

    # 4. Send via LINE Messaging API
    if LINE_BROADCAST == 1:
        url = "https://api.line.me/v2/bot/message/broadcast"
        payload = {
            "messages": [
                {"type": "text", "text": message_content}
            ]
        }
        print("Mode: PRODUCTION (Broadcast to all followers)")
    else:
        url = "https://api.line.me/v2/bot/message/push"
        payload = {
            "to": line_user_id,
            "messages": [
                {"type": "text", "text": message_content}
            ]
        }
        print(f"Mode: TEST (Push to single user: {line_user_id})")

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {line_token}"
    }

    print("Sending message to LINE...")
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=15)
        if response.status_code == 200:
            print("Successfully sent LINE notification!")
        else:
            print(f"Failed to send LINE message: {response.status_code} - {response.text}")
            sys.exit(1)
    except Exception as e:
        print(f"Error calling LINE API: {e}")
        sys.exit(1)

if __name__ == "__main__":
    send_line_message()
