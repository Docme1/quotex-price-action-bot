import os
import time
import json
import requests
import websocket
import telebot

TOKEN = os.getenv("BOT_TOKEN")
API_KEY = os.getenv("OTCHARTS_API_KEY")

HOST = "ws2.market-qx.info"
URL = f"wss://{HOST}/socket.io/?EIO=3&transport=websocket"

if not TOKEN:
    raise ValueError("BOT_TOKEN missing!")

bot = telebot.TeleBot(TOKEN)


@bot.message_handler(commands=["start", "help"])
def start(message):
    bot.reply_to(
        message,
        "Welcome to Quotex Price Action Bot!\n\n"
        "/testfeed - Test Quotex live feed\n"
        "/testapi - Test OTCharts API\n"
        "/signal - Signal status\n"
        "/pairs - Trading pairs"
    )


@bot.message_handler(commands=["testfeed"])
def testfeed(message):
    ws = None

    bot.reply_to(message, "Connecting to Quotex feed...")

    try:
        headers = {
            "Accept-Encoding": "gzip, deflate, br, zstd",
            "Accept-Language": "en-US,en;q=0.9",
            "Cache-Control": "no-cache",
            "Connection": "Upgrade",
            "Host": HOST,
            "Origin": "https://market-qx.info",
            "Pragma": "no-cache",
            "Sec-WebSocket-Version": "13",
            "Upgrade": "websocket",
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0 Safari/537.36"
            )
        }

        ws = websocket.create_connection(
            URL,
            header=headers,
            timeout=20
        )

        handshake = ws.recv()
        connection = ws.recv()

        if not str(handshake).startswith("0"):
            raise Exception("Invalid Engine.IO handshake")

        if connection != "40":
            raise Exception(f"Connection acknowledgement: {connection}")

        ws.send('42["instruments/follow","EURUSD_otc"]')
        ws.send(
            '42["instruments/update",'
            '{"asset":"EURUSD_otc","period":60}]'
        )
        ws.send('42["tick"]')

        ws.settimeout(10)

        messages = []

        for _ in range(10):
            try:
                data = ws.recv()
                messages.append(str(data)[:400])

                if "EURUSD_otc" in str(data):
                    break

            except websocket.WebSocketTimeoutException:
                break

        if messages:
            bot.reply_to(
                message,
                "QUOTEX CONNECTION SUCCESS!\n\n"
                "Handshake: Connected\n"
                "Pair: EURUSD_otc\n\n"
                "Server response:\n"
                + "\n".join(messages[:5])
                + "\n\nPrice verification still pending."
            )
        else:
            bot.reply_to(
                message,
                "Connected, but no market data received."
            )

    except Exception as e:
        bot.reply_to(
            message,
            "Feed Error:\n" + str(e)[:500]
        )

    finally:
        if ws:
            ws.close()


@bot.message_handler(commands=["testapi"])
def testapi(message):
    if not API_KEY:
        bot.reply_to(message, "OTCHARTS_API_KEY missing!")
        return

    try:
        r = requests.get(
            "https://otcharts.com/v1/venues",
            headers={"Authorization": f"Bearer {API_KEY}"},
            timeout=20
        )

        bot.reply_to(
            message,
            f"API Status: {r.status_code}\n{r.text[:1000]}"
        )

    except Exception as e:
        bot.reply_to(message, f"API Error: {e}")


@bot.message_handler(commands=["signal"])
def signal(message):
    bot.reply_to(
        message,
        "QUOTEX MARKET STATUS\n\n"
        "Feed verification: Pending\n"
        "1-minute candles: Pending\n"
        "Fractal analysis: Pending\n\n"
        "No unverified BUY/SELL signal generated."
    )


@bot.message_handler(commands=["pairs"])
def pairs(message):
    bot.reply_to(
        message,
        "QUOTEX TEST PAIR:\n"
        "EURUSD_otc\n\n"
        "Live price verification pending."
    )


print("Quotex Price Action Bot Started...")

bot.infinity_polling(
    skip_pending=True,
    timeout=30,
    long_polling_timeout=30
)
