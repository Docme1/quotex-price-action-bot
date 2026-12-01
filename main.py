import os
import requests
import telebot

TOKEN = os.getenv("BOT_TOKEN")
API_KEY = os.getenv("OTCHARTS_API_KEY")

if not TOKEN:
    raise ValueError("BOT_TOKEN missing!")

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(
        message,
        "Welcome to Quotex Price Action Bot!\n\n"
        "/testapi - Test OTCharts API\n"
        "/signal - Market signal status\n"
        "/pairs - Show available pairs"
    )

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
            f"API Status: {r.status_code}\n"
            f"Response: {r.text[:1500]}"
        )

    except Exception as e:
        bot.reply_to(message, f"API Error: {e}")

@bot.message_handler(commands=["testfeed"])
def testfeed(message):
    bot.reply_to(
        message,
        "Old blocked WebSocket feed removed.\n"
        "Please use /testapi to check Quotex API access."
    )

@bot.message_handler(commands=["signal"])
def signal(message):
    bot.reply_to(
        message,
        "Market data verification pending.\n"
        "No signal generated yet."
    )

@bot.message_handler(commands=["pairs"])
def pairs(message):
    otc = [
        "CAD/CHF", "USD/IDR", "USD/PHP", "USD/ZAR",
        "NZD/CAD", "USD/DZD", "USD/MXN", "EUR/NZD",
        "USD/EGP", "USD/ARS", "USD/INR", "USD/BDT",
        "NZD/JPY", "USD/NGN", "USD/BRL", "GBP/NZD",
        "NZD/CHF", "USD/COP", "USD/PKR", "NZD/USD",
        "AUD/NZD"
    ]

    live = [
        "EUR/JPY", "EUR/GBP", "AUD/CAD", "EUR/USD",
        "USD/JPY", "CAD/JPY", "GBP/USD", "AUD/CHF",
        "GBP/AUD", "AUD/JPY", "AUD/USD", "EUR/CHF",
        "CHF/JPY", "GBP/CHF", "GBP/JPY", "EUR/AUD",
        "EUR/CAD", "USD/CAD", "GBP/CAD", "USD/CHF"
    ]

    bot.reply_to(
        message,
        "QUOTEX WATCHLIST\n\nOTC PAIRS:\n"
        + "\n".join(otc)
        + "\n\nLIVE PAIRS:\n"
        + "\n".join(live)
        + "\n\nNote: Live feed verification pending."
    )

print("Quotex Bot Started...")
bot.infinity_polling()
