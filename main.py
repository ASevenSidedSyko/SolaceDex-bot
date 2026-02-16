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



# Fortune List - Used for WWM fortune command
fortunes = [
        
"Long-Tu was here! Fortune smiles upon you! (Screenshot and send this to me in DM and I'll reward you with 900 Pearls!)",
"The wind shifts tonight - walk where it calls, not where it pushes.",
"The wind shifts tonight — walk where it calls, not where it pushes.",
"A blade drawn in haste cuts only its wielder’s peace.",
"The river remembers every step you tried to forget.",
"Steel will test you, but patience will temper you.",
"A stranger’s kindness will alter your path within three days.",
"The mountain does not chase the storm — yet it remains.",
"Your silence will speak louder than your sword.",
"A broken bridge reveals a better crossing.",
"You will meet someone who mirrors your loneliness.",
"The next duel you avoid is the victory you seek.",
"Petals fall, but the tree remains rooted in truth.",
"Someone watches your growth with quiet admiration.",
"Your path is unbound, yet not without witness.",
"A test of loyalty approaches — choose the still heart.",
"The wind favors those who travel light.",
"The cold road ahead hides a warm fire.",
"A forgotten skill will soon save you.",
"Not every rival is your enemy.",
"The moon sees what pride refuses to admit.",
"Destiny bends toward those who do not beg it.",
"You will be offered power — it will cost more than coin.",
"Your restraint will build a future stronger than force.",
"The quiet disciple surpasses the loud master.",
"An old name will return to your life.",
"A wandering soul will find its answer in you.",
"The storm you fear is already passing.",
"Broken steel can be reforged — broken vows cannot.",
"Trust the path beneath your feet, even when unseen.",
"Your greatest rival will teach you mercy.",
"The wind carries both loss and legacy.",
"A lone wolf howls tonight — it may be you.",
"The blade you polish is not the one you will need.",
"What you release will return transformed.",
"A sealed door protects more than it withholds.",
"The bamboo bends, yet outlives the oak.",
"A moment of doubt protects you from a lifetime of regret.",
"Someone you underestimated will surprise you.",
"The sky does not answer prayers — it answers resolve.",
"A debt unpaid will resurface before winter.",
"In yielding, you gain ground unseen.",
"The wind does not comfort the fallen — it tests them.",
"Your solitude is sharpening you.",
"Expect no savior. Become one.",
"The pathless road is yours alone.",
"Frost preserves what fire would destroy.",
"You were never meant for crowded halls.",
"The storm has chosen you, not the village.",
"Shadows reveal truer shapes than sunlight.",
"A severed tie frees both hands.",
"Wander long enough, and the wind will whisper your name.",
"The wind does not mourn the fallen — it teaches the standing.",
"Your exile is a forge, not a prison.",
"Loneliness carves clarity where comfort would blur it.",
"No banner flies above you — that is your freedom.",
"A severed root may yet seed another forest.",
"They mistook your quiet for weakness. Let them.",
"The cold night hardens resolve better than praise ever could.",
"You were not abandoned — you were unclaimed.",
"The blade at your side trusts you more than people do.",
"When doors close, the wilderness answers.",
"A scar unseen shapes the sharpest edge.",
"Your shadow walks ahead of you now.",
"Outcasts see truths the sheltered never will.",
"The world grows uneasy when you stop asking permission.",
"Solitude has named you worthy.",
"You owe no explanation to the wind.",
"What cast you out has unknowingly prepared you.",
"The frost in your chest preserves something sacred",
"You were not meant to bloom in their garden.",
"Silence is the oath of the misunderstood.",
"Your path is narrow because it was never crowded.",
"The storm respects only those who endure it alone.",
"A broken alliance strengthens inner steel",
"The night has claimed you as its student.",
"They feared what they could not command.",
"Your restraint unsettles your enemies.",
"Walk without witnesses — destiny still watches.",
"Even the wolf learns to love its howl.",
"You are becoming something not easily forgiven.",
"The wind carries your name differently now.",
"The first step decides more than the final strike.",
"Watch the breath, not the blade.",
"Victory belongs to the calm pulse.",
"Hesitation wounds deeper than steel.",
"Your opponent fears something you do not see.",
"The duel begins before blades are drawn.",
"A single misstep will reveal a hidden truth.",
"Do not chase the strike — let it arrive.",
"Pride weakens the wrist.",
"The sharper blade is not always the deadlier one.",
"A feint within a feint awaits you.",
"Listen for the silence between movements.",
"The crowd clouds judgment. Ignore it.",
"The slower warrior often survives.",
"Mercy may earn you a future ally.",
"Anger telegraphs its intentions.",
"Your stance reveals your doubt",
"The duel you lose may win you wisdom.",
"Strike only when the wind agrees.",
"Not every duel ends with blood.",
"What you seek is quietly seeking you.",
"Patience outlives ambition.",
"A quiet decision will echo loudly",
"The answer you resist will return.",
"The smallest change alters the largest current.",
"Time forgives what pride will not.",
"A hidden ally stands nearer than expected.",
"Fear misnames opportunity.",
"The door you dread conceals growth.",
"You are closer than you believe.",
"Not all delays are denials.",
"Your shadow holds forgotten strength.",
"A memory will soon demand action.",
"Speak less. Observe more.",
"Something unfinished is about to resume.",
"Your resilience is being measured.",
"The next lesson will arrive disguised.",
"Let go, and the weight will shift.",
"A cycle nears completion.",
"Clarity follows discomfort.",
"Someone misunderstands your silence.",
"Change moves beneath the surface.",
"Do not confuse noise with importance.",
"The tide favors those who wait",
"You will recognize the sign when you see it.",
"A misstep today prevents a fall tomorrow.",
"The truth grows impatient.",
"Your influence stretches further than you know",
"An ending approaches without malice.",
"The burden you carry is lighter than last season.",
"A choice avoided will soon return.",
"The path forks for a reason.",
"Forgiveness frees more than the forgiven.",
"An old fear has weakened.",
"Confidence shifts unseen battles.",
"Something lost was making room.",
"Resolve attracts resolution.",
"The quiet hour will bring insight.",
"A new rhythm is forming.",
"Your endurance has not gone unnoticed.",
"An unexpected voice will guide you.",
"Doubt signals growth.",
"The wind changes in your favor.",
"You are shedding something necessary.",
"Your story bends toward strength.",
"A fragile beginning grows durable.",
"Listen before deciding.",
"A forgotten promise stirs.",
"What you guard may soon be tested.",
"Peace follows the brave admission.",
"The wind has written your name into a fate few survive — yet you will.",
"An impossible encounter approaches. It will redefine you.",
"The blade you carry is bound to a destiny older than memory.",
"You will stand at a crossroads where history shifts because of you.",
"A legend will begin quietly around your next choice.",
"You are not walking toward destiny — destiny is racing to keep up with you.",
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
    1132492394256932905: [???Destination Channel Here], # Alpha: source → destination
    1396187069071622184: [???Destination Channel Here], # Swarm: source → destination
    898301505113825340: [???Destination Channel Here], # Pheno: source → destination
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
async def chaosqueen(ctx):
    await ctx.send("Secret command? Never! A huge thank you to MysticAssassin and Where Winds Meet for giving me (Long-Tu) a reason to pull my hair out and repurpose my app from the ground up for this server!")

@bot.command()
async def uptime(ctx):
    now = datetime.utcnow()
    delta = now - start_time
    days, remainder = divmod(delta.total_seconds(), 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)

    time_string = f"{int(days)}d {int(hours)}h {int(minutes)}m {int(seconds)}s"

    embed = discord.Embed(
        title="⏱️ LotusDex Uptime",
        description=f"I've been running for **{time_string}**.",
        color=THEME_COLOR
    )
    await ctx.send(embed=embed)

@bot.command()
async def sit(ctx):
    await ctx.send("LotusDex didn't seem to understand... perhaps it could use a treat? 🍪")

@bot.command()
async def givetreat(ctx):
    await ctx.send(" A wild Long-Tu appears! 🤨'Did you really just try to feed my bot a treat?'' - Long-Tu.")

@bot.command()
async def yes(ctx):
    await ctx.send("😅'Well, that's just... weird.' - Long-Tu.")

@bot.command()
async def itisweird(ctx):
    await ctx.send("😵‍💫 *The wild Long-Tu has been thoroughly weirded out by your antics and has nothing left to say on the matter! He ran away!* 💨")

@bot.command()
async def whoareyou(ctx):
    await ctx.send("I am LotusDex, created by Abastian from Team Solace in PokeMMO! 🧾 I am a Discord bot designed to help with event tracking and provide some fun commands! Have you tried sd/commands yet? It's a great way to learn or remind yourself of what I can do!")

@bot.command()
async def test(ctx):
    await ctx.send("✅ LotusDex is online!")

@bot.command()
async def marco(ctx):
    await ctx.send("Polo!")

@bot.command()
async def coinflip(ctx):
    result = random.choice(['Heads', 'Tails'])
    await ctx.send(f'🪙 The coin landed on **{result}**!')

# Simple in-memory fortune data store

@bot.command()
async def dailyfortune(ctx):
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
        title="🔮 Your Daily Fortune 🔮",
        description=f"***{chosen_fortune}***\n\n**Lucky Numbers:** {', '.join(str(n) for n in lucky_numbers)}",
        color=THEME_COLOR
    )
    embed.set_footer(text=f"You've requested {count} fortune{'s' if count != 1 else ''} so far!")
    await ctx.send(embed=embed)

#SECRET COMMANDS: sd/thanksduders, sd/givetreat, sd/yesidid, sd/itisweird, sd/uptime

# Master Command Below

@bot.command(name='commands')
async def show_commands(ctx):
    embed = discord.Embed(title="📜 LotusDex Command List", description ="Here's a list of what I can do:", color=THEME_COLOR) 

    embed.add_field(name="'**__sd/commands__**'", value="🗺️ ◀️ You are here! Amazing! There's more to come so keep an eye out for updates!", inline=False)
    
    embed.add_field(name="'**__sd/dailyfortune__**'", value="🔮 Receive your daily fortune with lucky numbers!", inline=False)
    
    embed.add_field(name="'**__sd/hello__**'", value="👋 Greet me and get greeted back! How kind!", inline=False)
    
    embed.add_field(name="'**__sd/whoareyou__**'", value="ℹ️ Just some basic info about me! Do you actually care?", inline=False)
    
    embed.add_field(name="'**__sd/test__**'", value="💚 Make sure I am online and responsive! You DO care!", inline=False)
    
    embed.add_field(name="'**__sd/marco__**'", value="😱 Play Marco Polo with me! Ooo I LOVE this game!", inline=False)
    
    embed.add_field(name="'**__sd/coinflip__**'", value="🪙 Flip a coin! How fun!", inline=False)
    
    embed.add_field(name="'**__sd/sit__**'", value="🐶 Try to make me s- wait, what?", inline=False)
    
    await ctx.send(embed=embed)

# Run the Bot - Sincerely, Abastian, Former member of Team Solace, PokeMMO Trainer, now Wanderer Long-Tu in the Jianghu
bot.run(TOKEN)
