bot.py
import ccxt
import pandas as pd
import pandas_ta as ta
import time
import requests

# بياناتك الصحيحة
TOKEN = '8069607455:AAEhxizyxEEy7NGq1mDui5VJaZrBYJmkvWU'
CHAT_ID = '8283650531'

def send_msg(text):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage?chat_id={CHAT_ID}&text={text}&parse_mode=Markdown"
    try:
        requests.get(url, timeout=10)
    except:
        print("Telegram Error")

def get_data(symbol, timeframe, limit=150):
    try:
        exchange = ccxt.binance()
        bars = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
        df = pd.DataFrame(bars, columns=['time', 'open', 'high', 'low', 'close', 'vol'])
        return df
    except:
        return None

# رسالة الترحيب
send_msg("🚀 **تم تشغيل البوت بنجاح!**\nجاري مراقبة السوق الآن على فريمات (1h & 15m).")
print("Bot started...")

last_status_time = time.time()

def analyze():
    global last_status_time
    symbol = 'BTC/USDT'
    df_1h = get_data(symbol, '1h')
    df_15m = get_data(symbol, '15m')
    
    if df_1h is None or df_15m is None: return

    # حساب المؤشرات
    ema_200_1h = ta.ema(df_1h['close'], length=200).iloc[-1]
    current_price = df_1h['close'].iloc[-1]
    df_15m['RSI'] = ta.rsi(df_15m['close'], length=14)
    
    # حساب المناطق
    res_high = df_15m['high'].rolling(window=20).max().iloc[-2]
    sup_low = df_15m['low'].rolling(window=20).min().iloc[-2]
    
    last_close = df_15m['close'].iloc[-1]
    prev_close = df_15m['close'].iloc[-2]
    rsi_now = df_15m['RSI'].iloc[-1]
    rsi_prev = df_15m['RSI'].iloc[-2]

    found_signal = False

    # شرط الشراء
    if current_price > ema_200_1h and last_close <= (sup_low * 1.002) and last_close > prev_close and rsi_now > rsi_prev and rsi_now < 50:
        send_msg(f"🟢 **إشارة شراء مؤكدة**\nالسعر الحالي: {last_close}")
        found_signal = True
        time.sleep(900)

    # شرط البيع
    elif current_price < ema_200_1h and last_close >= (res_high * 0.998) and last_close < prev_close and rsi_now < rsi_prev and rsi_now > 50:
        send_msg(f"🔻 **إشارة بيع مؤكدة**\nالسعر الحالي: {last_close}")
        found_signal = True
        time.sleep(900)

    # رسالة الحالة كل 30 دقيقة
    if not found_signal and (time.time() - last_status_time) > 1800:
        send_msg("🔍 البوت يعمل بنشاط، لا توجد إشارة مطابقة للشروط حالياً.")
        last_status_time = time.time()

# الحلقة الدائمة
while True:
    try:
        analyze()
    except Exception as e:
        print(f"Loop Error: {e}")
    time.sleep(60)