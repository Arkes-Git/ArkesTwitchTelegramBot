import os
import json
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT"]
CLIENT_ID = os.environ["TWITCH_CLIENT_ID"]
SECRET = os.environ["TWITCH_CLIENT_SECRET"]
USERS = [u.strip() for u in os.environ.get("TWITCH_USERS", "").split(",") if u.strip()]
STATE_FILE = "state.json"


def twitch_token():
    r = requests.post(
        "https://id.twitch.tv/oauth2/token",
        params={"client_id": CLIENT_ID, "client_secret": SECRET,
                "grant_type": "client_credentials"},
        timeout=15,
    )
    r.raise_for_status()
    return r.json()["access_token"]


def live_streams(token):
    r = requests.get(
        "https://api.twitch.tv/helix/streams",
        headers={"Client-ID": CLIENT_ID, "Authorization": f"Bearer {token}"},
        params={"user_login": USERS},
        timeout=15,
    )
    r.raise_for_status()
    return {s["user_login"]: s for s in r.json().get("data", [])}


def send(text):
    requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        json={"chat_id": CHAT, "text": text, "parse_mode": "HTML"},
        timeout=15,
    )


state = {}
if os.path.exists(STATE_FILE):
    with open(STATE_FILE) as f:
        state = json.load(f)

token = twitch_token()
streams = live_streams(token)

for user in USERS:
    s = streams.get(user)
    was_live = state.get(user, False)
    if s and not was_live:
        send(
            f"🔴 <b>{s['user_name']}</b> начал стрим!\n"
            f"📺 {s['title']}\n"
            f"🎮 {s.get('game_name', '')}\n"
            f"https://twitch.tv/{user}"
        )
    if not s and was_live:
        send(f"⚪️ {user} завершил стрим")
    state[user] = bool(s)

with open(STATE_FILE, "w") as f:
    json.dump(state, f)

print("state:", state)
