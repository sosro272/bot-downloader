import telebot, os, yt_dlp
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = "9103975650:AAFKTNlPXZdGMaefB-1H26nPuiC9XTKTB7U"
bot = telebot.TeleBot(TOKEN)
data = {}

@bot.message_handler(commands=['start'])
def start(message):
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("Cara Pakai 📖", callback_data="help"))
    bot.reply_to(message, "👋 HALO! AKU BOT DOWNLOADER PRO\n\nCara 1: Kirim link TikTok / IG / YouTube\nCara 2: Ketik judul lagu aja, contoh:\nBernadya - Satu Bulan\n\nGas coba sekarang!", reply_markup=markup)

@bot.callback_query_handler(func=lambda c: c.data == "help")
def help_btn(call):
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "Cara pakai:\n1. Kirim link ATAU ketik judul lagu\n2. Pilih Video / MP3\n3. Tunggu file masuk!")

def tampilkan_info(message, url):
    try:
        with yt_dlp.YoutubeDL({'quiet': True, 'skip_download': True, 'noplaylist': True, 'extractor_args': {'youtube': {'player_client': ['android', 'web']}}, 'user_agent': 'Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36'}) as ydl:
            info = ydl.extract_info(url, download=False)
            judul = info.get('title', 'Tanpa Judul')[:60]
            durasi = info.get('duration', 0)
            uploader = info.get('uploader', 'Unknown')
            thumb = info.get('thumbnail')
            menit = f"{durasi//60}:{durasi%60:02d}" if durasi else "?"
    except:
        judul, menit, uploader, thumb = "Video", "?", "?", None
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("🎬 Video HD", callback_data="video"), InlineKeyboardButton("🎵 MP3 Lagu", callback_data="mp3"))
    teks = f"✅ KETEMU!\n\n🎬 {judul}\n👤 {uploader}\n⏱️ Durasi: {menit}\n\nMau download yang mana?"
    if thumb:
        bot.send_photo(message.chat.id, thumb, caption=teks, reply_markup=markup)
    else:
        bot.reply_to(message, teks, reply_markup=markup)

@bot.message_handler(func=lambda m: m.text and "http" in m.text)
def dari_link(message):
    data[message.from_user.id] = message.text.strip()
    tampilkan_info(message, message.text.strip())

@bot.message_handler(func=lambda m: m.text and "http" not in m.text and not m.text.startswith("/"))
def dari_judul(message):
    bot.reply_to(message, f"🔍 Lagi nyariin '{message.text}'...")
    try:
        with yt_dlp.YoutubeDL({'quiet': True, 'noplaylist': True}) as ydl:
            info = ydl.extract_info(f"ytsearch1:{message.text}", download=False)
            url = info['entries'][0]['webpage_url']
            data[message.from_user.id] = url
            tampilkan_info(message, url)
    except:
        bot.reply_to(message, "❌ Gak ketemu, coba judul lain.")

@bot.callback_query_handler(func=lambda c: c.data in ["video", "mp3"])
def proses(call):
    url = data.get(call.from_user.id)
    chat_id = call.message.chat.id
    try:
        bot.edit_message_caption("⏳ Lagi proses... sabar ya...", chat_id, call.message.message_id)
    except:
        bot.send_message(chat_id, "⏳ Lagi proses... sabar ya...")
    try:
        if call.data == "video":
            opts = {'format': 'best[ext=mp4]/best', 'outtmpl': '%(title)s.%(ext)s', 'noplaylist': True, 'quiet': True, 'merge_output_format': 'mp4', 'extractor_args': {'youtube': {'player_client': ['android', 'web']}}, 'user_agent': 'Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36'}
            prefix = "hasil."
        else:
            opts = {'format': 'bestaudio/best', 'outtmpl': '%(title)s.%(ext)s', 'noplaylist': True, 'quiet': True, 'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}], 'extractor_args': {'youtube': {'player_client': ['android', 'web']}}, 'user_agent': 'Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36'}
            prefix = "lagu."
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            judul = info.get('title', 'Hasil')
        for f in os.listdir("."):
            if f.startswith(prefix):
                with open(f, "rb") as file:
                    bot.send_document(chat_id, file, caption=f"✅ Berhasil!\n🎬 {judul}")
                os.remove(f)
                break
    except Exception as e:
        print("ERROR:", e)
        bot.send_message(chat_id, "❌ Gagal download. Coba link lain / cek sinyal kamu.")

print("Bot Pro jalan...")
bot.polling()
