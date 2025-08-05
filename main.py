import discord
from discord.ext import commands, tasks
import asyncio
from datetime import datetime, timedelta
import os
import random
import sqlite3

# ALL IMPORTS ABOVE THIS LINE

# Token for Discord Bot - SolaceDex
TOKEN = os.environ['TOKEN']

# Intents and Bot Setup:
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='sd/', intents=intents) # Command Prefix: sd/

# GLOBAL STORAGE - Used for storing data for SQLite (Persistent Disk Storage)
active_events = []
user_fortune_data = {}
THEME_COLOR = discord.Color.teal()
start_time = datetime.utcnow()


# SQLite Database Setup
  # Connect to or create the database file (SQLite)
db = sqlite3.connect('/data/fortune_data.db')
cursor = db.cursor()

  # Create the table if it doesn't exist (SQLite)
cursor.execute('''
    CREATE TABLE IF NOT EXISTS fortune_usage (
        user_id INTEGER PRIMARY KEY,
        last_used TEXT,
        count INTEGER
    )
''')
db.commit()

def load_fortune_data(user_id):
    cursor.execute("SELECT last_used, count FROM fortune_usage WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    if row:
        last_used = datetime.fromisoformat(row[0])
        count = row[1]
        return last_used, count
    else:
        return None, 0

def save_fortune_data(user_id, last_used, count):
    iso_time = last_used.isoformat()
    cursor.execute('''
        INSERT INTO fortune_usage (user_id, last_used, count)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET last_used = excluded.last_used, count = excluded.count
    ''', (user_id, iso_time, count))
    db.commit()



# Fortune List - Used for Pokefortune command
fortunes = [
        
    "A shiny Pokemon will reveal itself to you when you least expect it.",
"The next battle you face will teach you more than victory ever could.",
"Your journey will lead you to new and exciting places.",
"Your hard work and dedication to training will pay off in the near future.",
"An unexpected gift will arrive in your mailbox.",
"Catch first, questions later - today's wild encounter wil be worth it!",
"Patience will bring power; a rare evolution awaits.",
"Your next fishing trip will be reel successful!",
"Avoid tall grass today - danger stirs within.",
"You will soon meet a trainer who changes your journey forever.",
"A mystery item will soon find its way into your bag.",
"Today, your starter remembers why it chose you.",
"You will soon find a hidden item in a place you least expect.",
"Another trainer will challenge you to a battle, and you will win.",
"Another trainer will challenge you to a battle, and you will lose.",
"Another trainer will challenge you to a battle, and you will draw.",
"A wild encounter will test your skills and your patience.",
"A rare Pokemon will appear in your area.",
"You will lose a battle today, but it will be worth it.",
"You will win a battle today, but it will be hard fought.",
"Perhaps someone could use a little help today - be kind.",
"A new trainer will join your journey today.",
"Good IV Pokemon are waiting for you in the wild.",
"Bad IV Pokemon are waiting for you in the wild.",
"Perhaps you should try a new route today.",
"Perhaps you should try a new gym today.",
"Perhaps you should try a new trainer today.",
"Perhaps you should try a new Pokemon today.",
"Perhaps you should try a new item today.",
"Perhaps you should try a new move today.",
"Like a shiny Charizard, your journey will be a wild ride.",
"Like the infamous Gengar, your journey will be a dark ride.",
"Like the legendary Mewtwo, your journey will be a mysterious ride.",
"Like the mysterious Mew, your journey will be a magical ride.",
"Like the legendary Articuno, your journey will be a cood ride.",
"Like the legendary Zapdos, your journey will be an electrifying ride.",
"Like the legendary Moltres, your journey will be a fiery ride.",
"Like the legendary Raikou, your journey will be a thunderous ride.",
"Like the legendary Entei, your journey will be a volcanic ride.",
"Like the legendary Suicune, your journey will be a watery ride.",
"Like the legendary Lugia, your journey will be a sky-high ride.",
"Like the legendary Ho-Oh, your journey will be a flaming ride.",
"Like the legendary Celebi, your journey will be a time-traveling ride.",
"Like the legendary Kyogre, your journey will be a watery ride.",
"Like the legendary Groudon, your journey will be a volcanic ride.",
"Like the legendary Rayquaza, your journey will be a sky-high ride.",
"Like the legendary Jirachi, your journey will be a magical ride.",
"Like the legendary Deoxys, your journey will be a mysterious ride.",
"Like the legendary Uxie, your journey will will be a magical ride.",
"Like the legendary Mesprit, your journey will be a mysterious ride.",
"Like the legendary Azelf, your journey will be a dark ride.",
"Like the legendary Dialga, your journey will be a time-traveling ride.",
"Like the legendary Palkia, your journey will be a watery ride.",
"Like the legendary Heatran, your journey will be a volcanic ride.",
"Like the legendary Regigigas, your journey will be a sky-high ride.",
"Like the legendary Giratina, your journey will be a mysterious ride.",
"Like the legendary Cresselia, your journey will be a magical ride.",
"Like the legendary Phione, your journey will be a watery ride.",
"Like the legendary Manaphy, your journey will be a watery ride.",
"Like the legendary Darkrai, your journey will be a dark ride.",
"Like the legendary Shaymin, your journey will be a magical ride.",
"Like the legendary Arceus, your journey will be a mysterious ride.",
"Like the legendary Victini, your journey will be a flaming ride.",
"Like the adorable Snivy, your journey will be a grassy ride.",
"Like the adorable Tepig, your journey will be a fiery ride.",
"Like the adorable Oshawott, your journey will be a watery ride.",
"Like the adorable Chespin, your journey will be a grassy ride.",
"Like the adorable Fennekin, your journey will be a fiery ride.",
"Like the adorable Froakie, your journey will be a watery ride.",
"Like the adorable Rowlet, your journey will be a grassy ride.",
"Like the adorable Litten, your journey will be a fiery ride.",
"Like the adorable Popplio, your journey will be a watery ride.",
"Like the adorable Grookey, your journey will be a grassy ride.",
"Like the adorable Scorbunny, your journey will be a fiery ride.",
"Like the adorable Sobble, your journey will be a watery ride.",
"Like the adorable Sprigatito, your journey will be a grassy ride.",
"Like the adorable Fuecoco, your journey will be a fiery ride.",
"Like the adorable Quaxly, your journey will be a watery ride.",
"Like the adorable Cyndaquil, your journey will be a fiery ride.",
"Like the adorable Totodile, your journey will be a watery ride.",
"Like the adorable Chikorita, your journey will be a grassy ride.",
"Like the adorable Treecko, your journey will be a grassy ride.",
"Like the adorable Mudkip, your journey will be a watery ride.",
"Like the adorable Torchic, your journey will be a fiery ride.",
"Like the famous Pikachu, your journey will be an electrifying ride.",
"Like the versatile Eevee, your journey will be yours to decide.",
"Like the adorable Pichu, your journey will be an electrifying ride.",
"Like the adorable Togepi, your journey will be a magical ride.",
"Like the adorable Bulbasaur, your journey will be a grassy ride.",
"Like the adorable Charmander, your journey will be a fiery ride.",
"Like the adorable Squirtle, your journey will be a watery ride.",
"Like the adorable Turtwig, your journey will be a grassy ride.",
"Like the adorable Chimchar, your journey will be a fiery ride.",
"Like the adorable Piplup, your journey will be a watery ride.",
"Like the timeless Ash Ketchum, your journey will be a legendary ride.",
"Like the timeless Gary Oak, your journey will be a legendary ride.",
"You were born to be a Pokemon trainer.",
"You were born to be a Pokemon master.",
"You were born to be a Pokemon champion.",
"Your starter Pokemon will always be you best friend.",
"One day, you will be the very best, like no one ever was.",
"To catch them is your real test, to train them is your cause.",
"Each Pokemon has a story to tell, and you are the one who will hear it.",
"Your journey will be filled with adventure and excitement.",
"Your journey will be filled with danger and excitement.",
"Have you seen the evolution of the Pokedex? It's a work of art.",
"Have you seen a pair of gold teeth lately?",
"Rumor has it, if you whistle a certain tune, a Pokemon will appear.",
"Have you seen a Pokemon with a strange mark on its forehead?",
"There's a rumor that the mythical Pokemon, Mew, likes to hide under trucks.",
"Have you met Gary Oak? He's a legend in the Pokemon world.",
"Have you met Ash Ketchum? He's a legend in the Pokemon world.",
"Have you met Red? He's a legend in the Pokemon world.",
]



# Channel Mapping for Scrape/Relay: (Need approval from channel admin)
# Order: Alpha, Pheno, Swarm (Source:Destination,)
# ExampleBelow!
# Duders Channel ID's: Alpha: 1132492394256932905, Pheno: 1396187069071622184, Swarm: 898301505113825340
# ATok Channel ID's: Alpha: 1401693773683097652, Pheno: 1400946940492906497, Swarm: 1400947007605969017
# Solace Channel ID's: Alpha: 1401667276092084285, 
# Abastian's Test Server ID: 1401588029344321749, 1401612432350380184, 1401612544094765218- Don't need this for anything, just for reference in the event you may want to test it privately
# SOURCE text channel → list of DESTINATION announcement channels
channel_map = {
    1132492394256932905: [1401693773683097652, 1401667276092084285], # Alpha: source → destination
    1396187069071622184: [1400946940492906497, 1401667313639624805], # Swarm: source → destination
    898301505113825340: [1400947007605969017, 1401667362909847673], # Pheno: source → destination
}

# Expiry Task
@tasks.loop(seconds=60)
async def check_expired_events():
    now = datetime.utcnow()
    decay_time = timedelta(minutes=10)

    global active_events
    update_events = []
    for event in active_events:
        if event['active'] and event["end"] <= now:
            event['active'] = False
        if now - event["end"] <= decay_time:
            update_events.append(event)

    active_events = update_events

# Events
@bot.event
async def on_ready():
    print(f"✅ Bot is online as {bot.user}")
    check_expired_events.start()


@bot.event
async def on_message(message):
    # Ignore messages from other bots (including this one)
    if message.author.bot:
        return

    # Relay message from source channels to mapped destination channels
    source_id = message.channel.id
    if source_id in channel_map:
        for dest_id in channel_map[source_id]:
            dest_channel = bot.get_channel(dest_id)
            if isinstance(dest_channel, discord.TextChannel):
                try:
                    sent_message = await dest_channel.send(f"📡 Update from `{message.channel.name}`:\n{message.content}")
                    await sent_message.publish()
                except discord.Forbidden:
                    print(f"❌ Can't publish to {dest_channel.name}")
                except discord.HTTPException as e:
                    print(f"❌ Failed to send to {dest_channel.name}: {e}")

    # Process commands as usual
    await bot.process_commands(message)

@bot.event
async def on_command_error(ctx, error):
    await ctx.send(f"❌ Error: {str(error)}")

# Utility

async def update_channel(ctx):
    if not active_events:
        await ctx.send(" No active events")
        return

    embed = discord.Embed(title=" Solace Scout", color=THEME_COLOR)
    now = datetime.utcnow()
    grouped_events = {"alpha": [], "pheno": [], "swarm": []}

    for event in active_events:
        grouped_events[event["type"].lower()].append(event)

    for event_type, events in grouped_events.items():
        if not events:
            continue

        section = ""
        for event in events:
            base = f"{event['name']} at {event['location']}"
            if not event["active"]:
                section += f" {base} Expired\n"
            else:
                time_left = event["end"] - now
                mins, secs = divmod(int(time_left.total_seconds()), 60)
                section += f" {base} Ends in {mins}m {secs}s\n"

        embed.add_field(name=f"{event_type.capitalize()} Events", value=section, inline=False)

    await ctx.send(embed=embed)

# Core Commands

@bot.command()
async def hello(ctx):
    nickname = ctx.author.display_name
    await ctx.send(f"👋 Hey, {nickname}! SolaceDex hopes you're having a great day! Use sd/commands to see what I can do!")

@bot.command()
async def swarm(ctx, name: str, *, location: str):
    end_time = datetime.utcnow() + timedelta(minutes=30)
    active_events.append({"type": "swarm", "name": name, "location": location, "end": end_time, "active": True})
    await update_channel(ctx)

@bot.command()
async def pheno(ctx, name: str, *, location: str):
    end_time = datetime.utcnow() + timedelta(minutes=10)
    active_events.append({"type": "pheno", "name": name, "location": location, "end": end_time, "active": True})
    await update_channel(ctx)

@bot.command()
async def status(ctx):
    await update_channel(ctx)

@bot.command()
async def expire(ctx, event_type: str, name: str, *, location: str):
    found = False
    for event in active_events:
        if (event["type"].lower() == event_type.lower()
                and event["name"].lower() == name.lower()
                and event["location"].lower() == location.lower()
                and event["active"]):
            event["active"] = False
            found = True
            break

        if found:
            await ctx.send(f"✅ Marked `{event_type.capitalize()} - {name} @ {location}` as expired.")
        await update_channel(ctx)
    else:
        await ctx.send("❌ Could not find an active event matching that description.")

#Fun Commands

@bot.command()
async def thanksduders(ctx):
    await ctx.send("😊 Thank you to the PokeMMO Duders Discord community for their help in providing my bot with updates! You're all amazing!")

@bot.command()
async def uptime(ctx):
    now = datetime.utcnow()
    delta = now - start_time
    days, remainder = divmod(delta.total_seconds(), 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)

    time_string = f"{int(days)}d {int(hours)}h {int(minutes)}m {int(seconds)}s"

    embed = discord.Embed(
        title="⏱️ SolaceDex Uptime",
        description=f"I've been running for **{time_string}**.",
        color=THEME_COLOR
    )
    await ctx.send(embed=embed)

@bot.command()
async def sit(ctx):
    await ctx.send("SolaceDex didn't seem to understand... perhaps it could use a treat? 🍪")

@bot.command()
async def givetreat(ctx):
    await ctx.send(" A wild Abastian appears! 🤨'Did you really just try to feed my bot a treat?'' - Abastian.")

@bot.command()
async def yesidid(ctx):
    await ctx.send("😅'Well, that's just... weird.' - Abastian.")

@bot.command()
async def itisweird(ctx):
    await ctx.send("😵‍💫 *The wild Abastian has been thoroughly weirded out by your antics and has nothing left to say on the matter! He ran away!* 💨")

@bot.command()
async def whoareyou(ctx):
    await ctx.send("I am SolaceDex, created by Abastian from Team Solace in PokeMMO! 🧾 I am a Discord bot designed to help with event tracking and provide some fun commands! Have you tried sd/commands yet? It's a great way to learn or remind yourself of what I can do!")

@bot.command()
async def test(ctx):
    await ctx.send("✅ SolaceDex is online!")

@bot.command()
async def marco(ctx):
    await ctx.send("Polo!")

@bot.command()
async def coinflip(ctx):
    result = random.choice(['Heads', 'Tails'])
    await ctx.send(f'🪙 The coin landed on **{result}**!')

# Simple in-memory fortune data store

@bot.command()
async def pokefortune(ctx):
    user_id = ctx.author.id
    now = datetime.utcnow()

    # Load existing user data
    last_used, count = load_fortune_data(user_id)

    # If no data, initialize to 24+ hours ago
    if last_used is None:
        last_used = now - timedelta(hours=24)

    # Check 24-hour cooldown
    if now - last_used < timedelta(hours=24):
        remaining = timedelta(hours=24) - (now - last_used)
        hours, remainder = divmod(int(remaining.total_seconds()), 3600)
        minutes = remainder // 60
        await ctx.send(f"🕒 You must wait **{hours}h {minutes}m** before seeking another fortune, {ctx.author.mention}.")
        return

    # Generate fortune
    chosen_fortune = random.choice(fortunes)
    lucky_numbers = random.sample(range(1, 151), 5)
    count += 1

    # Save new data
    save_fortune_data(user_id, now, count)

    # Respond
    embed = discord.Embed(
        title="🔮 Your Daily PokeFortune 🔮",
        description=f"***{chosen_fortune}***\n\n**Lucky Numbers:** {', '.join(str(n) for n in lucky_numbers)}",
        color=THEME_COLOR
    )
    embed.set_footer(text=f"You've requested {count} fortune{'s' if count != 1 else ''} so far!")
    await ctx.send(embed=embed)

#SECRET COMMANDS: sd/thanksduders, sd/givetreat, sd/yesidid, sd/itisweird, sd/uptime

# Master Command Below

@bot.command(name='commands')
async def show_commands(ctx):
    embed = discord.Embed(title="📜 SolaceDex Command List", description ="Here's a list of what I can do:", color=THEME_COLOR) 

    embed.add_field(name="'**__sd/commands__**'", value="🗺️ ◀️ You are here!", inline=False)
    
    embed.add_field(name="'**__sd/expire__**'", value="🪦 Manually expire an event", inline=False)
    
    embed.add_field(name="'**__sd/alpha [name] [location]__**'", value="💀 Track a new Alpha event that may have snuck past our notice! (lasts 75 mins)", inline=False)
    
    embed.add_field(name="'**__sd/pheno [name] [location]__**'", value="🌎 Track a new Pheno event that may have snuck past our notice! (lasts 10 mins)", inline=False)
    
    embed.add_field(name="'**__sd/swarm [name] [location]__**'", value="‼️ Track a new Swarm event that may have snuck past our notice! (lasts 30 mins)", inline=False)
    
    embed.add_field(name="'**__sd/status__**'", value="🔎 Show all currently tracked events", inline=False)
    
    embed.add_field(name="'**__sd/pokefortune__**'", value="🔮 Receive your daily Pokémon-themed fortune with lucky numbers!", inline=False)
    
    embed.add_field(name="'**__sd/hello__**'", value="👋 Greet me and get greeted back!", inline=False)
    
    embed.add_field(name="'**__sd/whoareyou__**'", value="ℹ️ Just some basic info about me!", inline=False)
    
    embed.add_field(name="'**__sd/test__**'", value="💚 Make sure I am online and responsive!", inline=False)
    
    embed.add_field(name="'**__sd/marco__**'", value="😱 Play Marco Polo with me!", inline=False)
    
    embed.add_field(name="'**__sd/coinflip__**'", value="🪙 Flip a coin!", inline=False)
    
    embed.add_field(name="'**__sd/sit__**'", value="🐶 Try to make me s- wait, what?", inline=False)
    
    await ctx.send(embed=embed)

# Run the Bot - Sincerely, Abastian of Team Solace, PokeMMO Trainer
bot.run(TOKEN)