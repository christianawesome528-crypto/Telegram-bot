import os
import ffmpeg
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8759845185:AAHGt9nCh6OjBe2I9x4644YAcv6b7uRMnSU"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎙️ Voice ↔ Audio Converter Bot\n\n"
        "Send me a voice note → I’ll give you MP3\n"
        "Send me MP3/audio file → I’ll give you a voice note\n\n"
        "Works 24/7 💪"
    )

async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Converting voice note to MP3...")

    voice_file = await update.message.voice.get_file()
    ogg_path = "input.ogg"
    mp3_path = "output.mp3"
    await voice_file.download_to_drive(ogg_path)

    try:
        ffmpeg.input(ogg_path).output(mp3_path, audio_bitrate='128k').run(overwrite_output=True)
        with open(mp3_path, 'rb') as audio:
            await update.message.reply_audio(audio, title="Converted from voice note")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")
    finally:
        if os.path.exists(ogg_path): os.remove(ogg_path)
        if os.path.exists(mp3_path): os.remove(mp3_path)

async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Converting audio to voice note...")

    audio_file = await update.message.audio.get_file() if update.message.audio else await update.message.document.get_file()
    input_path = "input_audio"
    ogg_path = "output.ogg"
    await audio_file.download_to_drive(input_path)

    try:
        ffmpeg.input(input_path).output(ogg_path, acodec='libopus', audio_bitrate='64k').run(overwrite_output=True)
        with open(ogg_path, 'rb') as voice:
            await update.message.reply_voice(voice)
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")
    finally:
        if os.path.exists(input_path): os.remove(input_path)
        if os.path.exists(ogg_path): os.remove(ogg_path)

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.VOICE, handle_voice))
    app.add_handler(MessageHandler(filters.AUDIO | filters.Document.AUDIO, handle_audio))
    print("Voice converter bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
