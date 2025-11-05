"""
Ultimate Trading System v2.0 - Webhook Receiver & Telegram Sender
سرویس مستقل برای دریافت سیگنال‌های TradingView و ارسال به تلگرام
"""

from flask import Flask, request, jsonify
import requests
import json
import logging
import os
from datetime import datetime
import urllib.parse
import urllib.parse
import traceback

# تنظیم logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# تنظیمات تلگرام
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

# آدرس webhook TradingView
WEBHOOK_SECRET = os.getenv('WEBHOOK_SECRET', 'UTS_WEBHOOK_SECRET_2024')

if not TELEGRAM_BOT_TOKEN:
    logger.error("TELEGRAM_BOT_TOKEN not set!")
    exit(1)

if not TELEGRAM_CHAT_ID:
    logger.error("TELEGRAM_CHAT_ID not set!")
    exit(1)

def send_telegram_message(message):
    """
    ارسال پیام به تلگرام
    """
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "HTML"
        }
        
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            logger.info(f"Telegram message sent successfully")
            return True
        else:
            logger.error(f"Failed to send Telegram message: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"Error sending Telegram message: {str(e)}")
        return False

def parse_tradingview_data(data_string):
    """
    تجزیه و تحلیل داده‌های دریافتی از TradingView
    """
    try:
        # Decoding URL-encoded JSON
        decoded_data = urllib.parse.unquote(data_string)
        
        # Clean up the data string
        if decoded_data.startswith('data='):
            decoded_data = decoded_data[5:]  # Remove 'data=' prefix
        
        # Parse JSON
        signal_data = json.loads(decoded_data)
        return signal_data
        
    except Exception as e:
        logger.error(f"Error parsing TradingView data: {str(e)}")
        logger.error(f"Raw data: {data_string}")
        return None

def format_telegram_message(signal_data):
    """
    فرمت‌بندی پیام تلگنام با جزئیات کامل
    """
    try:
        signal_type = signal_data.get('signal', 'UNKNOWN')
        price = signal_data.get('price', 0)
        confidence = signal_data.get('confidence', 0)
        symbol = signal_data.get('symbol', 'UNKNOWN')
        timeframe = signal_data.get('timeframe', 'UNKNOWN')
        timestamp = signal_data.get('timestamp', 'UNKNOWN')
        
        # Add emojis based on signal type
        if signal_type == "ULTRA_STRONG_BUY":
            emoji = "🔥🔥🔥"
            signal_display = "🔥🔥🔥 خرید فوق‌العاده قوی 🔥🔥🔥"
            color = "🟢"
        elif signal_type == "ULTRA_STRONG_SELL":
            emoji = "🔥🔥🔥"
            signal_display = "🔥🔥🔥 فروش فوق‌العاده قوی 🔥🔥🔥"
            color = "🔴"
        elif signal_type == "STRONG_BUY":
            emoji = "🔥"
            signal_display = "🔥 خرید قوی 🔥"
            color = "🟢"
        elif signal_type == "STRONG_SELL":
            emoji = "🔥"
            signal_display = "🔥 فروش قوی 🔥"
            color = "🔴"
        elif signal_type == "BUY":
            emoji = "↗️"
            signal_display = "↗️ سیگنال خرید ↗️"
            color = "🟢"
        elif signal_type == "SELL":
            emoji = "↘️"
            signal_display = "↘️ سیگنال فروش ↘️"
            color = "🔴"
        elif signal_type == "VOLUME_CONFIRMATION":
            emoji = "📊"
            signal_display = "📊 تأیید حجم 📊"
            color = "🔵"
        elif signal_type == "MULTI_TIMEFRAME":
            emoji = "⏰"
            signal_display = "⏰ سیگنال چند تایم‌فریمی ⏰"
            color = "🟡"
        else:
            signal_display = f"📡 {signal_type}"
            color = "⚪"

        # Build the message
        message = f"""
{emoji} <b>Ultimate Trading System v2.0</b> {emoji}

{color} <b>{signal_display}</b> {color}

💰 <b>Symbol:</b> {symbol}
⏰ <b>Timeframe:</b> {timeframe}
💵 <b>Price:</b> {price:.6f} USDT

📈 <b>Confidence Level:</b> {confidence:.1f}%

🤖 <b>AI Analysis:</b>
   🧠 AI Score: {signal_data.get('ai_score', 0):.1f}%
   ⚡ ZandAI: {signal_data.get('zand_score', 0):.1f}%
   📊 Profitalgo: {signal_data.get('profit_score', 0):.1f}%

📊 <b>Technical Indicators:</b>
   📈 RSI: {signal_data.get('rsi', 0):.1f}
   📊 Volume: {signal_data.get('volume', 0):,}

🛡️ <b>Risk Management:</b>
   🎯 Stop Loss: {signal_data.get('stop_loss', 0):.6f}
   💎 Take Profit: {signal_data.get('take_profit', 0):.6f}
   ⚖️ Position Size: {signal_data.get('position_size', 0):.2f}
   📏 Risk:Reward = {signal_data.get('risk_reward', 0):.2f}:1

📍 <b>Volume Profile:</b>
   🔺 HVN: {signal_data.get('volume_profile', {}).get('hvn', 0):.6f}
   🔻 LVN: {signal_data.get('volume_profile', {}).get('lvn', 0):.6f}
   🎯 POC: {signal_data.get('volume_profile', {}).get('poc', 0):.6f}

🕐 <b>Time:</b> {timestamp}

---
⚠️ <i>این سیگنال بر اساس هوش مصنوعی و تحلیل تکنیکال تولید شده است.
معامله با مسئولیت خودتان انجام دهید.</i>
        """
        
        return message.strip()
        
    except Exception as e:
        logger.error(f"Error formatting message: {str(e)}")
        return f"خطا در پردازش سیگنال: {signal_data}"

@app.route('/webhook', methods=['GET', 'POST'])
def webhook():
    """
    Endpoint برای دریافت webhook از TradingView
    """
    try:
        # Get the raw data
        raw_data = request.get_data(as_text=True)
        logger.info(f"Received webhook data: {raw_data}")
        
        # Parse the data
        signal_data = parse_tradingview_data(raw_data)
        
        if signal_data is None:
            return jsonify({"error": "Failed to parse signal data"}), 400
        
        # Log the signal data
        logger.info(f"Signal data: {json.dumps(signal_data, indent=2)}")
        
        # Check signal type and only process enabled signals
        signal_type = signal_data.get('signal', '')
        
        # Filter signals based on type (you can configure this in environment variables)
        allowed_signals = os.getenv('ALLOWED_SIGNALS', '').split(',')
        if allowed_signals and allowed_signals[0] != '':
            if signal_type not in [s.strip() for s in allowed_signals]:
                logger.info(f"Signal type {signal_type} not in allowed signals")
                return jsonify({"status": "ignored", "reason": "signal_type_not_allowed"}), 200
        
        # Format message
        telegram_message = format_telegram_message(signal_data)
        
        # Send to Telegram
        success = send_telegram_message(telegram_message)
        
        if success:
            logger.info(f"Successfully processed signal: {signal_type}")
            return jsonify({
                "status": "success",
                "message": "Signal processed and sent to Telegram",
                "signal_type": signal_type
            }), 200
        else:
            logger.error(f"Failed to send Telegram message for signal: {signal_type}")
            return jsonify({
                "status": "failed", 
                "message": "Failed to send to Telegram",
                "signal_type": signal_type
            }), 500
            
    except Exception as e:
        logger.error(f"Webhook processing error: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint
    """
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Ultimate Trading System Webhook Receiver"
    }), 200

@app.route('/test', methods=['GET'])
def test_telegram():
    """
    تست ارسال پیام به تلگرام
    """
    test_message = f"""
🤖 <b>Test Message</b>

🚀 Ultimate Trading System v2.0 Webhook Receiver

✅ Webhook receiver is working correctly!

🕐 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---
<i>این یک پیام تست است.</i>
    """
    
    success = send_telegram_message(test_message)
    
    return jsonify({
        "status": "success" if success else "failed",
        "message": "Test message sent" if success else "Test message failed"
    }), 200 if success else 500

@app.route('/')
def index():
    """
    صفحه اصلی با راهنمایی
    """
    html = """
    <!DOCTYPE html>
    <html dir="rtl" lang="fa">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Ultimate Trading System v2.0 - Webhook Receiver</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
            .container { background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            h1 { color: #2c3e50; text-align: center; }
            .endpoint { background: #ecf0f1; padding: 10px; border-radius: 5px; margin: 10px 0; }
            .success { color: #27ae60; }
            .error { color: #e74c3c; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 Ultimate Trading System v2.0</h1>
            <h2>🎯 Webhook Receiver & Telegram Sender</h2>
            
            <div class="endpoint">
                <h3>📡 Webhook Endpoint:</h3>
                <p><code>/webhook</code> - دریافت سیگنال‌ها از TradingView</p>
            </div>
            
            <div class="endpoint">
                <h3>🔍 Health Check:</h3>
                <p><code>/health</code> - بررسی وضعیت سرویس</p>
            </div>
            
            <div class="endpoint">
                <h3>📱 Test Telegram:</h3>
                <p><code>/test</code> - ارسال پیام تست به تلگرام</p>
            </div>
            
            <h3>📋 Environment Variables:</h3>
            <ul>
                <li><code>TELEGRAM_BOT_TOKEN</code> - Token ربات تلگرام</li>
                <li><code>TELEGRAM_CHAT_ID</code> - Chat ID برای ارسال پیام</li>
                <li><code>WEBHOOK_SECRET</code> - Secret برای امنیت (اختیاری)</li>
                <li><code>ALLOWED_SIGNALS</code> - لیست سیگنال‌های مجاز (اختیاری)</li>
            </ul>
            
            <div class="success">
                <h3>✅ سرویس آماده است!</h3>
                <p>سرویس مستقل دریافت سیگنال و ارسال به تلگرام با موفقیت اجرا شده است.</p>
            </div>
        </div>
    </body>
    </html>
    """
    return html

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Starting webhook receiver on port {port}")
    logger.info(f"Telegram Bot Token: {TELEGRAM_BOT_TOKEN[:10]}...")
    logger.info(f"Chat ID: {TELEGRAM_CHAT_ID}")
    
    app.run(host='0.0.0.0', port=port, debug=debug)