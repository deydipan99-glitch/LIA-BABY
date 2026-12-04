
import os
import asyncio
import discord
import yt_dlp

from collections import deque
from discord.ext import commands
from discord import app_commands

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.voice_states = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

queues = {}
now_playing = {}

YDL_OPTIONS = {
    "format": "bestaudio/best",
    "quiet": True,
    "noplaylist": True,
    "default_search": "ytsearch",
    "source_address": "0.0.0.0"
}

FFMPEG_OPTIONS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn"
}


async def get_song(query):
    loop = asyncio.get_running_loop()

    def extract():
        with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
            info = ydl.extract_info(query, download=False)

            if "entries" in info:
                info = next(
                    (entry for entry in info["entries"] if entry),
                    None
                )

            if not info:
                raise ValueError("Song not found")

            return {
                "title": info.get("title", "Unknown"),
                "url": info["url"],
                "webpage": info.get("webpage_url", "")
            }

    return await loop.run_in_executor(None, extract)


async def play_next(guild_id):
    guild = bot.get_guild(guild_id)

    if not guild or not guild.voice_client:
        return

    vc = guild.voice_client
    queue = queues.get(guild_id, deque())

    if not queue:
        now_playing.pop(guild_id, None)
        return

    song = queue.popleft()
    now_playing[guild_id] = song

    source = discord.FFmpegPCMAudio(
        song["url"],
        **FFMPEG_OPTIONS
    )

    def after_play(error):
        if error:
            print("Playback error:", error)

        future = asyncio.run_coroutine_threadsafe(
            play_next(guild_id),
            bot.loop
        )

        try:
            future.result()
        except Exception as exc:
            print("Queue error:", exc)

    vc.play(source, after=after_play)


@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash commands")
    except Exception as e:
        print("Sync error:", e)

    print(f"Bot online: {bot.user}")


@bot.tree.command(name="join", description="Join your voice channel")
async def join(interaction: discord.Interaction):
    if not interaction.user.voice:
        return await interaction.response.send_message(
            "Pehle voice channel join karo!",
            ephemeral=True
        )

    channel = interaction.user.voice.channel
    vc = interaction.guild.voice_client

    if vc:
        await vc.move_to(channel)
    else:
        await channel.connect()

    await interaction.response.send_message(
        f"Connected to **{channel.name}**"
    )


@bot.tree.command(name="play", description="Play a song or add it to queue")
@app_commands.describe(query="Song name or YouTube URL")
async def play(interaction: discord.Interaction, query: str):
    await interaction.response.defer()

    if not interaction.user.voice:
        return await interaction.followup.send(
            "Pehle voice channel join karo!"
        )

    guild_id = interaction.guild.id
    channel = interaction.user.voice.channel
    vc = interaction.guild.voice_client

    try:
        if not vc:
            vc = await channel.connect()
        elif vc.channel != channel:
            await vc.move_to(channel)

        song = await get_song(query)

        if guild_id not in queues:
            queues[guild_id] = deque()

        if not vc.is_playing() and not vc.is_paused():
            queues[guild_id].appendleft(song)
            await play_next(guild_id)
            message = f"▶️ Now Playing: **{song['title']}**"
        else:
            queues[guild_id].append(song)
            message = f"➕ Added to Queue: **{song['title']}**"

        await interaction.followup.send(message)

    except Exception as e:
        await interaction.followup.send(f"Error: {str(e)}")


@bot.tree.command(name="skip", description="Skip current song")
async def skip(interaction: discord.Interaction):
    vc = interaction.guild.voice_client

    if vc and (vc.is_playing() or vc.is_paused()):
        vc.stop()
        await interaction.response.send_message("⏭️ Song skipped!")
    else:
        await interaction.response.send_message("Nothing is playing!")


@bot.tree.command(name="pause", description="Pause music")
async def pause(interaction: discord.Interaction):
    vc = interaction.guild.voice_client

    if vc and vc.is_playing():
        vc.pause()
        await interaction.response.send_message("⏸️ Music paused!")
    else:
        await interaction.response.send_message("Nothing is playing!")


@bot.tree.command(name="resume", description="Resume music")
async def resume(interaction: discord.Interaction):
    vc = interaction.guild.voice_client

    if vc and vc.is_paused():
        vc.resume()
        await interaction.response.send_message("▶️ Music resumed!")
    else:
        await interaction.response.send_message("Music is not paused!")


@bot.tree.command(name="stop", description="Stop music and clear queue")
async def stop(interaction: discord.Interaction):
    guild_id = interaction.guild.id
    vc = interaction.guild.voice_client

    queues[guild_id] = deque()
    now_playing.pop(guild_id, None)

    if vc:
        vc.stop()
        await vc.disconnect()

    await interaction.response.send_message("⏹️ Music stopped!")


@bot.tree.command(name="queue", description="Show music queue")
async def show_queue(interaction: discord.Interaction):
    guild_id = interaction.guild.id
    queue = queues.get(guild_id, deque())

    if not queue:
        return await interaction.response.send_message(
            "Queue is empty!"
        )

    songs = list(queue)[:10]
    result = "\n".join(
        f"{i+1}. {song['title']}"
        for i, song in enumerate(songs)
    )

    await interaction.response.send_message(
        f"🎵 **Music Queue**\n{result}"
    )


@bot.tree.command(name="nowplaying", description="Show current song")
async def nowplaying(interaction: discord.Interaction):
    song = now_playing.get(interaction.guild.id)

    if song:
        await interaction.response.send_message(
            f"🎶 Now Playing: **{song['title']}**"
        )
    else:
        await interaction.response.send_message(
            "Nothing is playing!"
        )


@bot.tree.command(name="leave", description="Leave voice channel")
async def leave(interaction: discord.Interaction):
    vc = interaction.guild.voice_client

    if vc:
        queues[interaction.guild.id] = deque()
        now_playing.pop(interaction.guild.id, None)
        await vc.disconnect()
        await interaction.response.send_message("👋 Left voice channel!")
    else:
        await interaction.response.send_message("I am not in a voice channel!")


bot.run(TOKEN)
          
