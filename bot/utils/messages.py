WELCOME_NEW = """
🎉 <b>Xoş gəldiniz, {name}!</b>

Siz uğurla qeydiyyatdan keçdiniz. 

🤖 Mən <b>Video Downloader Bot</b>-am. Mənə video linki göndərin, mən onu sizin üçün yükləyib göndərim!

<b>Dəstəklənən platformalar:</b>
▶️ YouTube
📸 Instagram (Reels, Video)
📌 Pinterest Video
👍 Facebook Video
🐦 X (Twitter) Video

Aşağıdakı menyudan seçim edin 👇
"""

WELCOME_BACK = """
👋 <b>Xoş gəldiniz, {name}!</b>

Menyudan istədiyinizi seçin 👇
"""

BLOCKED_USER = """
🚫 <b>Hesabınız bloklanıb.</b>

Ətraflı məlumat üçün admin ilə əlaqə saxlayın.
"""

ASK_FOR_LINK = """
📥 <b>Video Yüklə</b>

Zəhmət olmasa video linkini göndərin.

<b>Dəstəklənən platformalar:</b>
▶️ YouTube
📸 Instagram
📌 Pinterest
👍 Facebook
🐦 X (Twitter)

❌ Geri qayıtmaq üçün "Ləğv et" düyməsini basın.
"""

INVALID_URL = """
❌ <b>Səhv link!</b>

Göndərdiyiniz link düzgün deyil. Zəhmət olmasa düzgün video linkini göndərin.

<b>Nümunə:</b>
• <code>https://youtube.com/watch?v=...</code>
• <code>https://instagram.com/reel/...</code>
"""

UNSUPPORTED_PLATFORM = """
⚠️ <b>Dəstəklənməyən platforma!</b>

Bu platforma hələlik dəstəklənmir.

<b>Dəstəklənən platformalar:</b>
▶️ YouTube
📸 Instagram
📌 Pinterest
👍 Facebook
🐦 X (Twitter)
"""

CHECKING_LINK = "🔎 <b>Link yoxlanılır...</b>"
DOWNLOADING_VIDEO = "📥 <b>Video yüklənir...</b>\n\n⏳ Zəhmət olmasa gözləyin..."
PROCESSING_VIDEO = "⚙️ <b>Video emal edilir...</b>"
SENDING_VIDEO = "📤 <b>Video göndərilir...</b>"

DOWNLOAD_SUCCESS = """
✅ <b>Video uğurla yükləndi!</b>

📊 Ölçü: {size}
🌐 Platforma: {platform}
"""

DOWNLOAD_ERROR = """
❌ <b>Xəta baş verdi!</b>

{error}

Zəhmət olmasa başqa link sınayın və ya daha sonra cəhd edin.
"""

DAILY_LIMIT_REACHED = """
⚠️ <b>Gündəlik limit doldu!</b>

Siz bu gün maksimum sayda ({limit}) video yüklədiniz.
Sabah yenidən cəhd edin.
"""

FILE_TOO_LARGE = """
❌ <b>Fayl çox böyükdür!</b>

Video faylı Telegram limitini ({max_size}MB) aşır.
Daha kiçik video sınayın.
"""

CANCELLED = "❌ Əməliyyat ləğv edildi.\n\n🏠 Ana menyuya qayıtdınız."

PROFILE_INFO = """
👤 <b>Hesabım</b>

🆔 Telegram ID: <code>{telegram_id}</code>
👤 Ad Soyad: {full_name}
📱 İstifadəçi adı: {username}
📥 Yüklənmiş videolar: <b>{total_downloads}</b>
📅 Qeydiyyat tarixi: {created_at}
⏰ Son istifadə: {last_used_at}
"""

HELP_TEXT = """
ℹ️ <b>Kömək</b>

<b>Necə istifadə etmək olar?</b>

1️⃣ <b>Video Yüklə</b> düyməsini basın
2️⃣ Video linkini göndərin
3️⃣ Botu gözləyin - o, videonu avtomatik yükləyib sizə göndərəcək

<b>Dəstəklənən platformalar:</b>
▶️ YouTube (normal video, Shorts)
📸 Instagram (Reels, IGTV, Post video)
📌 Pinterest (Video pinlər)
👍 Facebook (Video postlar)
🐦 X/Twitter (Video tweetlər)

<b>Məhdudiyyətlər:</b>
📦 Maksimum fayl ölçüsü: 50MB
🔢 Gündəlik limit: 20 video

<b>Problemlər?</b>
Əgər video yüklənmirsə:
• Linkin düzgün olduğunu yoxlayın
• Videonun ictimai olduğunu yoxlayın
• Daha sonra yenidən cəhd edin
"""

CONTACT_TEXT = """
📞 <b>Əlaqə</b>

Sual və təklifləriniz üçün:

👨‍💻 Admin: @admin_username
📧 Email: support@example.com

⏰ İş saatları: 09:00 - 18:00 (Bakı vaxtı)
"""

PLATFORM_NAMES = {
    "youtube": "▶️ YouTube",
    "instagram": "📸 Instagram",
    "pinterest": "📌 Pinterest",
    "facebook": "👍 Facebook",
    "twitter": "🐦 X (Twitter)",
    "unknown": "❓ Naməlum",
}


def format_file_size(size_bytes: float) -> str:
    if size_bytes < 1024:
        return f"{size_bytes:.0f} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes/1024:.1f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes/(1024**2):.1f} MB"
    return f"{size_bytes/(1024**3):.1f} GB"
