import os
import telebot
import threading
from market_qx_candles import MarketQX

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("BOT_TOKEN missing!")

bot = telebot.TeleBot(TOKEN)


@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(
        message,
        "Welcome to Quotex Price Action Bot!\n\n"
        "/testfeed - Test live Quotex feed\n"
        "/signal - Market signal status"
    )


@bot.message_handler(commands=["signal"])
def signal(message):
    bot.reply_to(
        message,
        "Market data verification pending.\n"
        "No signal generated yet."
    )


@bot.message_handler(commands=["testfeed"])
def testfeed(message):

    def check_feed():
        qx = None

        try:
            bot.reply_to(message, "Live feed check ho raha hai...")

            qx = MarketQX().connect(wait_instruments=20)

            assets = [
                a for a in qx.instruments
                if "usdjpy" in a.lower()
                and "otc" in a.lower()
            ]

            if not assets:
                bot.reply_to(message, "USDJPY OTC pair nahi mila.")
                return

            asset = assets[0]
            received = threading.Event()
            result = {}

            def on_tick(a, ts, price, *args):
                if a == asset:
                    result["price"] = price
                    received.set()

            qx.on_tick(on_tick)
            qx.follow(asset, 60)

            if received.wait(20):
                bot.reply_to(
                    message,
                    f"Live tick received!\n"
                    f"{asset}: {result['price']}\n"
                    "Quotex price matching pending."
                )
            else:
                bot.reply_to(message, "Live tick receive nahi hui.")

        except Exception as e:
            bot.reply_to(message, f"Feed error: {e}")

        finally:
            if qx:
                qx.close()

    threading.Thread(
        target=check_feed,
        daemon=True
    ).start()
@bot.message_handler(commands=["pairs"])
def pairs(message):
    bot.reply_to(
        message,
        "Quotex Watchlist:\n\n"
        "CAD/CHF OTC\n"
        "Status: Live data not verified."
    )
@bot.message_handler(commands=["pairs"])
def pairs(message):
    otc_pairs = [
        "CAD/CHF", "USD/IDR", "USD/PHP", "USD/ZAR",
        "NZD/CAD", "USD/DZD", "USD/MXN", "EUR/NZD",
        "USD/EGP", "USD/ARS", "USD/INR", "USD/BDT",
        "NZD/JPY", "USD/NGN", "USD/BRL", "GBP/NZD",
        "NZD/CHF", "USD/COP", "USD/PKR", "NZD/USD",
        "AUD/NZD"
    ]

    live_pairs = [
        "EUR/JPY", "EUR/GBP", "AUD/CAD", "EUR/USD",
        "USD/JPY", "CAD/JPY", "GBP/USD", "AUD/CHF",
        "GBP/AUD", "AUD/JPY", "AUD/USD", "EUR/CHF",
        "CHF/JPY", "GBP/CHF", "GBP/JPY", "EUR/AUD",
        "EUR/CAD", "USD/CAD", "GBP/CAD", "USD/CHF"
    ]

    text = "QUOTEX WATCHLIST\n\n"
    text += "OTC PAIRS:\n" + "\n".join(otc_pairs)
    text += "\n\nLIVE PAIRS:\n" + "\n".join(live_pairs)
    text += "\n\nNote: List user-provided hai. Live feed verified nahi."

    bot.reply_to(message, text)
print("Quotex Bot Started...")
bot.infinity_polling()
