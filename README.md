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
