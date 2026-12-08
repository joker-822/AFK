import os
import json
import time
import random
import asyncio
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.errors import FloodWaitError

API_ID = int(os.environ.get("API_ID", 34639096))
API_HASH = os.environ.get("API_HASH", "af1417629fe696f8119fbc9bec28de34")
SESSION_STRING = os.environ.get(
    "SESSION_STRING",
    "1BVtsOKoBu33tFfACqds2uYkQ-0_QWKkvyv0BYD1sk6CADMS2WdpK_lB_1fv6DpR-tRedtKhh2cqOdGF-nf0XreiwnpTfmtVCHDJ3bdQYXvbJXiq721lrgy9s-81OKKz6J_w--qdWkotMAIwiO2o8lEfAbMr5bAUMWLCe8GS7f0vGKWO7CwqtbE-BflZdUAy-lWS-CE2zZGQOg89PF2RW82GcUD3g1aWjlq6RjZCjgb3LvqPHHfjJc8z4PauIdl9DeHmtrbybut6nJeJrzYqiasUopj7lTtRHybZdnWioQgGueyKXqhI4vidl4EeAK6wvw2tl6dpziXyJiKndtykS0leENMvfu5Y=",
).strip()

REPLY_LINES = [
    "✨ မင်္ဂလာပါခင်ဗျာ။",
    "လက်ရှိအချိန်တွင် ခေတ္တမအားလပ်သေးသဖြင့် မက်ဆေ့ချ်ကို တွေ့ရှိသည်နှင့် ⏳ အမြန်ဆုံး ပြန်လည်ဆက်သွယ်ပေးပါမည်။",
    "💬 အခြားဆက်သွယ်ရန် လမ်းကြောင်း",
    "• Messenger: https://m.me/thetwei06",
    "နားလည်ပေးမှုအတွက် ကျေးဇူးတင်ပါသည်။ 🙏",
]

COOLDOWN_SECONDS = 86400  # 24 နာရီ (24 * 60 * 60 = 86400 စက္ကန့်)
STATE_FILE = "replied_users.json"

client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)
state_lock = asyncio.Lock()


def load_replied_users():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return {str(k): float(v) for k, v in data.items()}
        except Exception:
            return {}
    return {}


def save_replied_users(data):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f)


last_replied = load_replied_users()


async def send_human_reply(event):
    await asyncio.sleep(random.uniform(3.0, 8.0))
    for idx, line in enumerate(REPLY_LINES):
        async with client.action(event.chat_id, "typing"):
            await asyncio.sleep(random.uniform(1.0, 2.2))
            if idx == 0:
                await event.reply(line, link_preview=False)
            else:
                await client.send_message(event.chat_id, line, link_preview=False)
        if idx < len(REPLY_LINES) - 1:
            await asyncio.sleep(random.uniform(1.2, 2.5))


@client.on(events.NewMessage(outgoing=True))
async def owner_test_commands(event):
    text = (event.raw_text or "").strip()
    if text == "/testreply":
        try:
            await send_human_reply(event)
        except FloodWaitError as e:
            print(f"FloodWaitError on /testreply: {e.seconds}s")
            await asyncio.sleep(e.seconds + 2)
        except Exception as e:
            print(f"/testreply error: {e}")
    elif text == "/resetreply":
        async with state_lock:
            last_replied.clear()
            save_replied_users(last_replied)
        await event.reply("✅ 24h Cooldown မှတ်တမ်းများကို ရှင်းလင်းပြီးပါပြီ။")


@client.on(events.NewMessage(incoming=True))
async def auto_reply(event):
    if not event.is_private:
        return

    sender = await event.get_sender()
    if not sender or getattr(sender, "bot", False) or getattr(sender, "is_self", False):
        return

    user_key = str(sender.id)
    now = time.time()

    async with state_lock:
        prev_time = last_replied.get(user_key, 0)
        if (now - prev_time) < COOLDOWN_SECONDS:
            return
        last_replied[user_key] = now
        save_replied_users(last_replied)

    try:
        await send_human_reply(event)
    except FloodWaitError as e:
        print(f"FloodWaitError: {e.seconds} စက္ကန့် စောင့်ရပါမည်။")
        async with state_lock:
            last_replied.pop(user_key, None)
            save_replied_users(last_replied)
        await asyncio.sleep(e.seconds + 2)
    except Exception as e:
        print(f"Reply error: {e}")


async def main():
    await client.start()
    print("Railway Premium Telegram Auto-Reply (Line-by-Line) စတင်အလုပ်လုပ်နေပါပြီ...")
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
