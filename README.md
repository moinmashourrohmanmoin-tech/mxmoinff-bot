# MXMOINFF_AI_ATO_BET

## নতুন Termux-এ install

```bash
pkg update -y && pkg install python git gh firefox geckodriver -y
```

```bash
pip install selenium seleniumbase pyTelegramBotAPI psutil
```

## GitHub থেকে নামানো

```bash
gh auth login
```

```bash
cd ~ && gh repo clone moinmashourrohmanmoin-tech/mxmoinff-bot && cd mxmoinff-bot
```

## নতুন Telegram bot token

Telegram-এ @BotFather খুলে /newbot লিখুন, নাম ও username দিন, token copy করুন।

## Firebase তৈরি

1. https://console.firebase.google.com খুলে Add project, নাম দিন, Create project।
2. বামে Build > Realtime Database > Create Database > Start in locked mode > Enable।
3. Rules ট্যাবে নিচের rules বসিয়ে Publish করুন:

```json
{
  "rules": {
    ".read": false,
    ".write": false,
    "sessions": {".read": true, ".write": true},
    "user_tasks": {".read": true, ".write": true},
    "terminals": {".read": true, ".write": true},
    "manager_events": {".read": true, ".write": true},
    "bot_users": {".read": true, ".write": true},
    "user_access": {".read": true, ".write": true},
    "admin_settings": {".read": "auth != null", ".write": "auth != null"},
    "passkeys": {".read": "auth != null", ".write": "auth != null"}
  }
}
```

4. Database URL copy করে bot code-এ নিজের Firebase RTDB URL বসান।

## AI Studio দিয়ে নতুন Admin Panel

AI Studio-তে নতুন project খুলে এই prompt দিন:

```text
MXMOINFF_AI_PRO-এর জন্য নিরাপদ Admin Panel বানাও।
1. /admin খুললে Admin Panel আসবে, Firebase Gmail login লাগবে।
2. License key create, delete, block, unblock করা যাবে, key hashed থাকবে।
3. Live session list: Platform, Status, Name, Username, Telegram ID, Chat ID, masked Account Number, Balance, Target Profit, Step, Wins/Losses, Worker, Started, Last Active।
4. Account Number masked দেখাবে, যেমন 131****268। Account password: Hidden - not stored।
5. প্রত্যেক user-এর Block, Unblock, Delete, Stop Trading বাটন থাকবে।
6. Homepage-এ শুধু bot info আর @mxmoinff থাকবে, API/code/admin link থাকবে না।
7. Bot sync-এর জন্য /api/bot/session, /api/bot/control, /api/bot/ack route থাকবে, BOT_SYNC_SECRET env দিয়ে check হবে।
কিছু বদলাবে না, শুধু এটাই বানাও।
```

Env-এ BOT_SYNC_SECRET নিজের বানানো secret বসিয়ে Publish করুন।

## Bot চালানো

```bash
python run_bot.py
```

BOT_TOKEN prompt এলে নিজের token দিন, BOT_SYNC_SECRET prompt-এ Admin Panel-এর একই secret দিন। Token/password/secret GitHub-এ দেবেন না।

## নতুন সব setup করে নতুন bot চালানো (শুরু থেকে শেষ)

1. নতুন Telegram bot token নিন: @BotFather > /newbot > নাম > username > token copy।
2. নতুন Firebase project + Realtime Database + উপরের rules Publish করুন, Database URL copy করুন।
3. AI Studio prompt দিয়ে নতুন Admin Panel বানিয়ে BOT_SYNC_SECRET বসিয়ে Publish করুন।
4. Termux-এ install + clone করুন (উপরের command)।
5. নিজের Firebase URL বসান:

```bash
export FIREBASE_RTDB_URL="https://আপনার-project-default-rtdb.firebaseio.com"
```

6. Bot চালান:

```bash
cd ~/mxmoinff-bot && python run_bot.py
```

7. BOT_TOKEN prompt-এ নতুন token, BOT_SYNC_SECRET prompt-এ Admin Panel-এর secret দিন।
8. Log-এ MANAGER ACTIVE, WORKER ACTIVE, Admin Panel sync=ON দেখুন।
9. Telegram-এ নিজের bot খুলে /start দিন, platform বেছে নম্বর/password দিয়ে login করুন।
10. TARGET আর STEPS দিয়ে START করুন। Target পূর্ণ হলে bot AUTO STOP হবে।
