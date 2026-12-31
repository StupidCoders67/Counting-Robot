import discord
from discord.ext import commands
import logging
from dotenv import load_dotenv
import json
import os
from pathlib import Path

load_dotenv()
token = os.getenv("DISCORD_TOKEN")

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='$', intents=intents)

STATE_FILE = Path(__file__).with_name("counting_state.json")


def load_counting_state():
    if not STATE_FILE.exists():
        return {}
    try:
        with STATE_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return {}


def save_counting_state(state):
    temporary_file = STATE_FILE.with_suffix(".tmp")
    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(state, file, indent=2)
    temporary_file.replace(STATE_FILE)


counting_state = load_counting_state()


def get_channel_state(channel_id):
    key = str(channel_id)
    if key not in counting_state:
        counting_state[key] = {"count": 0, "last_user_id": None}
    return counting_state[key]


@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name} - {bot.user.id}')
    print('------')


@bot.event
async def on_message(message):
    if message.author.bot:
        return

    channel_state = get_channel_state(message.channel.id)

    try:
        number = int(message.content.strip())
    except ValueError:
        await bot.process_commands(message)
        return

    expected = channel_state["count"] + 1
    if number == expected and str(message.author.id) != channel_state["last_user_id"]:
        channel_state["count"] = number
        channel_state["last_user_id"] = str(message.author.id)
        save_counting_state(counting_state)
        await message.add_reaction("✅")
    else:
        channel_state["count"] = 0
        channel_state["last_user_id"] = None
        save_counting_state(counting_state)
        try:
            await message.delete()
        except discord.HTTPException:
            pass
        await message.channel.send(
            f"❌ Counting reset! The next number is **1**. "
            f"({message.author.mention} sent **{message.content}**.)"
        )

    await bot.process_commands(message)


@bot.command(name="count")
async def count_command(ctx):
    state = get_channel_state(ctx.channel.id)
    await ctx.send(f"Current count: **{state['count']}**")


@bot.command(name="resetcount")
@commands.has_permissions(manage_guild=True)
async def reset_count_command(ctx):
    state = get_channel_state(ctx.channel.id)
    state["count"] = 0
    state["last_user_id"] = None
    save_counting_state(counting_state)
    await ctx.send("Counting reset. The next number is **1**.")


@bot.command(name="setcount")
@commands.has_permissions(manage_guild=True)
async def set_count_command(ctx, number: int):
    if number < 0:
        await ctx.send("The count cannot be negative.")
        return

    state = get_channel_state(ctx.channel.id)
    state["count"] = number
    state["last_user_id"] = None
    save_counting_state(counting_state)
    await ctx.send(f"Count set to **{number}**. The next number is **{number + 1}**.")


@count_command.error
@reset_count_command.error
@set_count_command.error
async def counting_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("You need the Manage Server permission to use that command.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("Please provide a whole number for the count.")


if __name__ == "__main__":
    if not token:
        raise RuntimeError("DISCORD_TOKEN is not set in the environment")
    bot.run(token, log_handler=handler)
