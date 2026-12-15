#!/usr/bin/env python3
"""
Telegram Multi-Reaction Bot (শুধু Python স্ট্যান্ডার্ড লাইব্রেরি লাগে, কোনো ইনস্টল দরকার নেই)

কীভাবে কাজ করে:
  Telegram-এ একটা বট একটা মেসেজে সর্বোচ্চ ১টা রিয়াকশন দিতে পারে।
  তাই একসাথে অনেক রিয়াকশন দিতে একাধিক বট ব্যবহার করা হয় -
  প্রতিটি বট একটা করে আলাদা ইমোজি দেয়, ফলে মেসেজে অনেকগুলো রিয়াকশন জমা হয়।

সেটআপ:
  1. @BotFather থেকে যত ইচ্ছা বট বানান (যত বেশি বট = তত বেশি রিয়াকশন)।
  2. সবগুলো বটকে গ্রুপ/চ্যানেলে অ্যাড করুন (চ্যানেলে অ্যাডমিন করুন)।
  3. গ্রুপ/চ্যানেলের Reactions সেটিংসে ইমোজিগুলো Allowed রাখুন।
  4. রান করুন:
       export BOT_TOKENS="টোকেন1,টোকেন2,টোকেন3"
       python3 reaction_bot.py
     প্রথম টোকেনের বট মেসেজ শোনে, বাকিরা শুধু রিয়াকশন দেয়।
"""
import json
import os
import random
import sys
import threading
import time
import urllib.error
import urllib.request

# Telegram-এ বৈধ স্ট্যান্ডার্ড রিয়াকশন ইমোজি
EMOJIS = [
    "👍", "❤", "🔥", "🥰", "👏", "😁", "🤯", "😱", "🎉", "🤩",
    "🙏", "👌", "😍", "🐳", "💯", "🤣", "⚡", "🏆", "😎", "👀",
    "🤝", "🫡", "😇", "🍓", "💘", "🦄", "😘", "🤗", "🕊", "🆒",
]

TOKENS = [t.strip() for t in os.environ.get("BOT_TOKENS", "9183999300:AAEJMSvnAdSU4fmZSVfdJlebMRuZOzCMQj4,9202141183:AAGy_hwlvhp0y8acQRzgXZ5sUlEN9nmr4Gs,9200106225:AAFZ8OFYBcBMcpu4CrCnIHgrFfbxy3uf9aQ,9175585028:AAFVeHCMbYM4ZtkunLcWL9pA4O-7q5U1qMA,9277758065:AAF6uDHILyNAXtxYxIZDinrK5Arb-0Gew7w,9058333383:AAGLJZZ7LoR3AIn48Zim__WNfPx6rdSSWvE,9154786675:AAEbyo_I6y9htV1YFaXH34-Zcu5Bzu87EqY,9182217019:AAGbTTIErilRuL3LoP4ROTawha-9rZMkM8Q,8457774106:AAE6kbxngyBrIASxCRr0gDXBPnm0uoNDRMs,9171324852:AAGnkcRXgwyuieqXVry9t-ELIT2GwYEwUao,9060420483:AAGcpscYsDFOgesLSiWyOcMnWP51gLjw740").split(",") if t.strip()]
if not TOKENS:
    sys.exit("BOT_TOKENS সেট করা নেই। উদাহরণ: export BOT_TOKENS='tok1,tok2,tok3'")


def api(token, method, payload=None, timeout=60):
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/{method}",
        data=json.dumps(payload or {}).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return json.load(e)
        except Exception:
            return {"ok": False, "description": str(e)}
    except Exception as e:
        return {"ok": False, "description": str(e)}


def react(token, chat_id, message_id, emoji):
    res = api(token, "setMessageReaction", {
        "chat_id": chat_id,
        "message_id": message_id,
        "reaction": [{"type": "emoji", "emoji": emoji}],
    })
    if not res.get("ok"):
        print(f"[!] {emoji} ব্যর্থ: {res.get('description')}")
    return res


def react_all(chat_id, message_id):
    # প্রতিটি বট আলাদা ইমোজি পায় (ইমোজি কম পড়লে রিপিট হবে)
    emojis = random.sample(EMOJIS, min(len(TOKENS), len(EMOJIS)))
    while len(emojis) < len(TOKENS):
        emojis.append(random.choice(EMOJIS))
    for tok, emo in zip(TOKENS, emojis):
        threading.Thread(target=react, args=(tok, chat_id, message_id, emo), daemon=True).start()


def main():
    me = api(TOKENS[0], "getMe")
    print("মূল বট:", me.get("result", {}).get("username"), "| মোট বট:", len(TOKENS))
    offset = None
    while True:
        res = api(TOKENS[0], "getUpdates", {
            "offset": offset,
            "timeout": 30,
            "allowed_updates": ["message", "channel_post"],
        }, timeout=45)
        if not res.get("ok"):
            print("getUpdates ত্রুটি:", res.get("description"))
            time.sleep(3)
            continue
        for u in res["result"]:
            offset = u["update_id"] + 1
            m = u.get("message") or u.get("channel_post")
            if m:
                react_all(m["chat"]["id"], m["message_id"])


if __name__ == "__main__":
    main()
