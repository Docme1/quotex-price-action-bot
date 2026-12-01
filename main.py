import os
import time
import requests
import websocket
import telebot

# =========================
# CONFIGURATION
# =========================

TOKEN = os.getenv("BOT_TOKEN")
API_KEY = os.getenv("OTCHARTS_API_KEY")

FEED_URL = (
    "wss://ws2.market-qx.info/socket.io/"
    "?EIO=3&transport=websocket"
)

if not TOKEN:
    raise ValueError("BOT_TOKEN missing!")

bot = telebot.TeleBot(TOKEN)


# =========================
# START COMMAND
# =========================

@bot.message_handler(commands=["start", "help"])
def start(message):
    bot.reply_to(
        message,
        "Welcome to Quotex Price Action Bot!\n\n"
        "/testfeed - Test Quotex live feed\n"
        "/testapi - Test OTCharts API\n"
        "/signal - Signal status\n"
        "/pairs - Show trading pairs\n"
        "/help - Help"
    )


# =========================
# QUOTEX LIVE FEED TEST
# =========================

@bot.message_handler(commands=["testfeed"])
def testfeed(message):

    bot.reply_to(
        message,
        "Testing Quotex WebSocket connection..."
    )

    ws = None

    try:
        ws = websocket.create_connection(
            FEED_URL,
            timeout=15,
            origin="https://qxbroker.com"
        )

        handshake = ws.recv()

        if not handshake:
            raise Exception("Empty server response")

        ws.send("40")

        responses = []

        end_time = time.time() + 10

        while time.time() < end_time:
            try:
                response = ws.recv()
                if response:
                    responses.append(str(response)[:300])
            except websocket.WebSocketTimeoutException:
                break

        if responses:
            bot.reply_to(
                message,
                "WebSocket Connected!\n\n"
                "Handshake: "
                + str(handshake)[:200]
                + "\n\nServer messages:\n"
                + "\n".join(responses[:5])
                + "\n\nNote: Price data still needs verification."
            )
        else:
            bot.reply_to(
                message,
                "Connection established, but no data received."
            )

    except Exception as e:
        bot.reply_to(
            message,
            "Quotex Feed Error:\n"
            + str(e)[:500]
        )

    finally:
        if ws:
            try:
                ws.close()
            except Exception:
                pass


# =========================
# OTCHARTS API TEST
# =========================

@bot.message_handler(commands=["testapi"])
def testapi(message):

    if not API_KEY:
        bot.reply_to(
            message,
            "OTCHARTS_API_KEY missing!"
        )
        return

    try:
        response = requests.get(
            "https://otcharts.com/v1/venues",
            headers={
                "Authorization": f"Bearer {API_KEY}"
            },
            timeout=20
        )

        bot.reply_to(
            message,
            f"API Status: {response.status_code}\n"
            f"Response: {response.text[:1000]}"
        )

    except Exception as e:
        bot.reply_to(
            message,
            f"API Error: {str(e)[:500]}"
        )


# =========================
# SIGNAL STATUS
# =========================

@bot.message_handler(commands=["signal"])
def signal(message):

    bot.reply_to(
        message,
        "QUOTEX MARKET STATUS\n\n"
        "Live feed verification: Pending\n"
        "Candle analysis: Pending\n"
        "Fractal strategy: Pending\n\n"
        "No BUY/SELL signal generated.\n"
        "Waiting for verified Quotex data."
    )


# =========================
# TRADING PAIRS
# =========================

@bot.message_handler(commands=["pairs"])
def pairs(message):

    otc = [
        "CAD/CHF", "USD/IDR", "USD/PHP",
        "USD/ZAR", "NZD/CAD", "USD/DZD",
        "USD/MXN", "EUR/NZD", "USD/EGP",
        "USD/ARS", "USD/INR", "USD/BDT",
        "NZD/JPY", "USD/NGN", "USD/BRL",
        "GBP/NZD", "NZD/CHF", "USD/COP",
        "USD/PKR", "NZD/USD", "AUD/NZD"
    ]

    live = [
        "EUR/JPY", "EUR/GBP", "AUD/CAD",
        "EUR/USD", "USD/JPY", "CAD/JPY",
        "GBP/USD", "AUD/CHF", "GBP/AUD",
        "AUD/JPY", "AUD/USD", "EUR/CHF",
        "CHF/JPY", "GBP/CHF", "GBP/JPY",
        "EUR/AUD", "EUR/CAD", "USD/CAD",
        "GBP/CAD", "USD/CHF"
    ]

    bot.reply_to(
        message,
        "QUOTEX WATCHLIST\n\n"
        "OTC PAIRS:\n"
        + "\n".join(otc)
        + "\n\nLIVE PAIRS:\n"
        + "\n".join(live)
        + "\n\nNote: Price feed verification pending."
    )


# =========================
# START BOT
# =========================

print("Quotex Price Action Bot Started...")

bot.infinity_polling(
    skip_pending=True,
    timeout=30,
    long_polling_timeout=30
)
