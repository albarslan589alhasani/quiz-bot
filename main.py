import os
import asyncio
from flask import Flask, request
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

app = Flask(__name__)

# التوكين والمعرف
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "8996717724:AAESb9rTW_a8kA5YzRVT8hyr2dNcyeeCXAI")
CHAT_ID = int(os.environ.get("CHAT_ID", "-1003746176680"))

telegram_app = ApplicationBuilder().token(TOKEN).build()

@app.route('/')
@app.route('/healthz')
def health_check():
    return "Bot is alive!", 200

async def process_quiz_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    text = update.message.text.strip()
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    if len(lines) < 3:
        await update.message.reply_text("⚠️ يرجى إرسال السؤال وفي الأسطر التالية الخيارات (مع وضع نجمة * جنب الخيار الصحيح).")
        return

    question = lines[0]
    raw_options = lines[1:]
    
    options = []
    correct_option_id = None

    for index, opt in enumerate(raw_options):
        if opt.endswith('*'):
            clean_opt = opt[:-1].strip()
            correct_option_id = index
        elif opt.startswith('*'):
            clean_opt = opt[1:].strip()
            correct_option_id = index
        else:
            clean_opt = opt
        options.append(clean_opt)

    if correct_option_id is None:
        await update.message.reply_text("❌ لم يتم تحديد الإجابة الصحيحة! ضع نجمة (*) بجانب الإجابة الصحيحة.")
        return

    try:
        await context.bot.send_poll(
            chat_id=CHAT_ID,
            question=question,
            options=options,
            type="quiz",
            correct_option_id=correct_option_id,
            is_anonymous=True
        )
        await update.message.reply_text("✅ تم تحويل النص ونشر السؤال في الجروب بنجاح!")
    except Exception as e:
        await update.message.reply_text(f"❌ حدث خطأ أثناء النشر: {e}")

telegram_app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), process_quiz_text))

if __name__ == '__main__':
    loop = asyncio.get_event_loop()
    loop.run_until_complete(telegram_app.initialize())
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 8080)))
