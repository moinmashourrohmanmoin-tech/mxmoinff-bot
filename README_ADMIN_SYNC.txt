MXMOINFF_AI_ATO_BET + Web Admin Panel Sync (fix103)
====================================================

আগের bot-এর login / TARGET / STEPS / তিন API signal / target AUTO STOP
logic বদলানো হয়নি। শুধু web Admin Panel sync যোগ হয়েছে:
- Manager (ab.py): /start, platform select, user text-এ blocked check;
  LOGIN_SUCCESS / WINGO_READY / LIVE_TELEMETRY / BALANCE_RESPONSE /
  TARGET_ACHIEVED / STOP_LOSS event-এ session POST।
- Worker (abc.py): login শুরুর আগে blocked check; trading loop-এ
  blocked/stopTrading check + live session POST + stop হলে /api/bot/ack।
- Account number শুধু masked (যেমন 131****268)। Password কখনো পাঠানো হয় না।
- Panel বন্ধ/unreachable হলে bot আগের মতোই চলবে (fail-open)।
  শুধু Admin Panel থেকে explicit Block / Stop Trading দিলেই বন্ধ হবে।

Termux-এ চালানোর আগে (secret নিজেরটা বসান, chat-এ পাঠাবেন না):
  export ADMIN_PANEL_URL="https://mxmoinff-ai-wingo-30s-1.ai.studio"
  export BOT_SYNC_SECRET="<AI Studio-তে দেওয়া একই secret>"
  termux-wake-lock
  python run_bot.py

BOT_TOKEN আগের মতোই run_bot.py prompt / env থেকে যাবে; code-এ নেই।
Run log-এ "[RUN] fix103 Admin Panel sync=ON" দেখলে sync চালু।
