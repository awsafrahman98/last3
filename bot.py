import os
import discord
from discord.ext import commands
from openai import OpenAI

# -------------------- Configuration --------------------
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TARGET_CHANNEL_ID = os.getenv("TARGET_CHANNEL_ID", "")  # optional, reply only in this channel
BOT_PREFIX = os.getenv("BOT_PREFIX", "!")

# -------------------- Discord setup --------------------
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=BOT_PREFIX, intents=intents)

# -------------------- OpenAI setup --------------------
client = OpenAI(api_key=OPENAI_API_KEY)

# System prompt: funny Banglish + smart
SYSTEM_PROMPT = (
    "You are a funny, chill Bangladeshi Discord bot. "
    "Reply in Banglish (Bangla + English mix) with humor. "
    "You are smart, logical, and answer like ChatGPT in casual style."
)

# -------------------- Helper --------------------
def should_respond(message: discord.Message) -> bool:
    if message.author.bot:
        return False
    if TARGET_CHANNEL_ID:
        return str(message.channel.id) == str(TARGET_CHANNEL_ID)
    if bot.user.mentioned_in(message) or message.content.startswith(BOT_PREFIX):
        return True
    return False

# -------------------- Events --------------------
@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")

@bot.event
async def on_message(message):
    if not should_respond(message):
        return

    user_msg = message.content
    # remove prefix if used
    if user_msg.startswith(BOT_PREFIX):
        user_msg = user_msg[len(BOT_PREFIX):].strip()

    if not user_msg:
        return

    try:
        # OpenAI call
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg}
            ],
            max_tokens=200  # ensure this is an int, not float
        )

        reply = response.choices[0].message.content
        await message.channel.send(reply)

    except Exception as e:
        await message.channel.send(f"Areh bhai, kichu problem hoise 😅\nError: {str(e)[:300]}")
        print("Error:", e)

# -------------------- Run Bot --------------------
bot.run(DISCORD_TOKEN)
