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

## Bot চালানো

```bash
python run_bot.py
```

BOT_TOKEN prompt এলে নিজের token দিন। Token/password GitHub-এ দেবেন না।

## Firebase setup

1. Firebase Console-এ নতুন project বানান।
2. Realtime Database চালু করুন।
3. Rules-এ sessions, user_tasks, terminals, manager_events, bot_users, user_access read/write true দিন; admin_settings ও passkeys auth != null রাখুন।
4. Bot code-এ নিজের Firebase RTDB URL বসান।

## AI Studio দিয়ে নতুন Admin Panel

1. AI Studio-তে নতুন project খুলুন।
2. Admin Panel বানাতে বলুন: Gmail login, license key create/delete/block/unblock, live session list।
3. Env-এ BOT_SYNC_SECRET নিজের বানানো secret বসিয়ে Publish করুন।
4. Termux-এ bot চালানোর সময় BOT_SYNC_SECRET prompt-এ একই secret দিন।
5. Admin Panel: https://mxmoinff-ai-wingo-30s-1.ai.studio/admin

Secret/token/password GitHub-এ দেবেন না।
