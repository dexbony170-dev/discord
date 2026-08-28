import os
# تحديث تلقائي لمكتبة السحب أول ما يشتغل البوت
os.system('pip install --upgrade yt-dlp --quiet')

import discord
from discord.ext import commands
import yt_dlp

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)

ytdl_format_options = {
    'format': 'bestaudio/best',
    'extractaudio': True,
    'audioformat': 'mp3',
    'outtmpl': '%(extractor)s-%(id)s-%(title)s.%(ext)s',
    'restrictfilenames': True,
    'noplaylist': True,
    'nocheckcertificate': True,
    'ignoreerrors': False,
    'logtostderr': False,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'auto',
    'source_address': '0.0.0.0',
}

ffmpeg_options = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
    'options': '-vn'
}

ytdl = yt_dlp.YoutubeDL(ytdl_format_options)

@bot.event
async def on_ready():
    print(f'========================================')
    print(f' البوت شغال ومحدث جاهز: {bot.user.name}')
    print(f'========================================')

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    content = message.content.strip()

    # 1. أمر إيقاف الأغنية مع البقاء في الفويس
    if content in ['قف', 'ايقاف', 'وقف']:
        if message.guild and message.guild.voice_client:
            if message.guild.voice_client.is_playing():
                message.guild.voice_client.stop()
                await message.channel.send('⏸️ تم إيقاف الأغنية، والبوت باقي بالفويس!')
            else:
                await message.reply('ماكو شي قاعد يشتغل أصلاً!')
        return

    # 2. أمر إخراج البوت من الفويس نهائياً
    if content == 'طلعه':
        if message.guild and message.guild.voice_client:
            await message.guild.voice_client.disconnect()
            await message.channel.send('👋 طلعت من الفويس!')
        else:
            await message.reply('البوت مو داخل فويس أصلاً!')
        return

    # 3. أمر التشغيل بالبحث (ش ...)
    if content.startswith('ش '):
        query = content[2:].strip()
        
        if not message.guild:
            return

        voice_client = message.guild.voice_client
        if not voice_client:
            if message.author.voice:
                try:
                    voice_client = await message.author.voice.channel.connect()
                except Exception as e:
                    print(e)
                    await message.channel.send('صار خطأ بالدخول للفويس.')
                    return
            else:
                await message.reply('دخل روم فويس الأول!')
                return

        await message.channel.send(f'🔍 جاري البحث في اليوتيوب عن: {query} 🎵')

        try:
            data = ytdl.extract_info(f"ytsearch:{query}", download=False)
            if 'entries' in data:
                data = data['entries'][0]
            
            url = data['url']
            title = data['title']

            if voice_client.is_playing():
                voice_client.stop()

            source = discord.FFmpegPCMAudio(url, **ffmpeg_options)
            voice_client.play(source)

            await message.channel.send(f'🎶 شغال الآن: **{title}**')
        except Exception as e:
            print(e)
            await message.reply('صار خطأ بمحاولة جلب الأغنية من اليوتيوب!')

bot.run('MTU0MjkwMjY2MDA1NzgwMDcxNA.GbqxGK.BKgIbQHvxB5AWbRYCJsB6lKxTTkQKckIlXq5lQ')