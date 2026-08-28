from flask import Flask, Response
from threading import Thread
import os
import sys

app = Flask(__name__)
bot_status = "not connected"


@app.route("/")
def home():
    return Response(f"Discord bot is {bot_status}", mimetype="text/plain")


def run():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)


def keep_alive():
    t = Thread(target=run, daemon=True)
    t.start()


def _run_discord_bot():
    global bot_status
    import main as bot_main

    if not bot_main.token:
        bot_status = "missing token"
        print("token is not set", flush=True)
        return
    try:
        bot_main.run_bot()
    except Exception as exc:
        bot_status = "error connecting to Discord"
        print(f"Discord bot failed: {exc}", flush=True)
        raise


def _start_bot_for_wsgi():
    Thread(target=_run_discord_bot, daemon=True).start()


# Render often auto-detects Flask and starts `gunicorn webserver:app`,
# which never runs main.py. Start the bot in that case.
if "gunicorn" in sys.modules:
    _start_bot_for_wsgi()
