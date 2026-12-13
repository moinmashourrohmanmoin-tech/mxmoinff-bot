# MXMOINFF নতুন Admin Panel README

## AI Studio দিয়ে নতুন Admin Panel বানানো

1. AI Studio খুলে নতুন project নিন।
2. নিচের prompt হুবহু দিন:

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

3. Env/Secrets-এ BOT_SYNC_SECRET নিজের বানানো secret বসান।
4. Publish/Republish করুন।
5. Admin Panel খুলুন: https://mxmoinff-ai-wingo-30s-1.ai.studio/admin
6. Gmail দিয়ে login করে license key বানান।

## Bot-এর সঙ্গে connect

```bash
cd ~/mxmoinff-bot && python run_bot.py
```

BOT_SYNC_SECRET prompt-এ Admin Panel-এর একই secret দিন। Log-এ Admin Panel sync=ON এলে connect হয়েছে।

Secret/token/password GitHub-এ দেবেন না।
