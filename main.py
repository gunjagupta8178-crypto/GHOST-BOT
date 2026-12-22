import discord
from discord.ext import commands
import os, json, random, io, asyncio, datetime, urllib.request
from PIL import Image, ImageDraw, ImageFont

TOKEN = os.getenv("TOKEN")
OWNER_ID = 1436596991965659238

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# --- DATA SAVE ---
WELCOME_CHANNEL = {}
VERIFY_ROLE = {}
LEVEL_CHANNEL = {}
AUTO_RESPONSES = {}
LEVEL_FILE = "levels.json"

def load_levels():
    if os.path.exists(LEVEL_FILE):
        with open(LEVEL_FILE, "r") as f:
            return json.load(f)
    return {}

def save_levels(d):
    with open(LEVEL_FILE, "w") as f:
        json.dump(d, f)

def get_level(xp):
    level = 1
    need = 100
    while xp >= need:
        xp = xp - need
        level = level + 1
        need = need + 100
    return level, need - xp

def is_admin(interaction):
    return interaction.user.guild_permissions.administrator or interaction.user.id == OWNER_ID

def make_card(member, title, subtitle, level_text=None):
    W = 900
    H = 300
    img = Image.new("RGB", (W, H), (30, 10, 10))
    draw = ImageDraw.Draw(img, "RGBA")
    for i in range(60):
        draw.ellipse([-100 - i * 5, -100 - i * 5, W + 100 + i * 5, H + 100 + i * 5], outline=(180, 30, 30, 20))
    try:
        avatar_bytes = urllib.request.urlopen(str(member.display_avatar.url)).read()
        avatar = Image.open(io.BytesIO(avatar_bytes)).convert("RGB").resize((180, 180))
    except:
        avatar = Image.new("RGB", (180, 180), (100, 100, 100))
    mask = Image.new("L", (180, 180), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 180, 180), fill=255)
    img.paste(avatar, (50, 60), mask)
    draw.ellipse((50, 60, 230, 240), outline=(255, 255, 255), width=5)
    try:
        f_small = ImageFont.truetype("arial.ttf", 30)
        f_big = ImageFont.truetype("arialbd.ttf", 70)
        f_name = ImageFont.truetype("arial.ttf", 32)
    except:
        f_small = ImageFont.load_default()
        f_big = ImageFont.load_default()
        f_name = ImageFont.load_default()
    draw.text((280, 60), title, font=f_small, fill=(255, 200, 200))
    if level_text:
        draw.text((280, 100), level_text, font=f_big, fill=(255, 255, 255))
    else:
        draw.text((280, 100), subtitle, font=f_big, fill=(255, 255, 255))
    draw.text((280, 200), str(member.display_name)[:20], font=f_name, fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

@bot.event
async def on_ready():
    print(f"Bot Online: {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} commands")
    except Exception as e:
        print(e)

# ============ WELCOME - JIS CHANNEL ME /welcome KAROGE WAHI SET ============
@bot.tree.command(name="welcome", description="Is channel ko Welcome channel set karo")
async def welcome_cmd(interaction: discord.Interaction):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ Only Admin!", ephemeral=True)
    WELCOME_CHANNEL[str(interaction.guild_id)] = interaction.channel_id
    await interaction.response.send_message(f"✅ Welcome ab {interaction.channel.mention} me ayega, image ke sath!", ephemeral=True)

@bot.event
async def on_member_join(member):
    ch_id = WELCOME_CHANNEL.get(str(member.guild.id))
    if ch_id:
        ch = member.guild.get_channel(int(ch_id))
        if ch:
            card = make_card(member, "WELCOME", f"Welcome to {member.guild.name}")
            file = discord.File(card, filename="welcome.png")
            embed = discord.Embed(title=f"Welcome {member.display_name}! 👋", description=f"Welcome to **{member.guild.name}**!\nMembers ab: **{member.guild.member_count}**\n/rules padhna mat bhoolna!", color=0xFF0000)
            embed.set_image(url="attachment://welcome.png")
            await ch.send(embed=embed, file=file)

# ============ VERIFICATION - SS JAISE ============
class VerifyView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Verify Now", style=discord.ButtonStyle.success, custom_id="verify_now")
    async def verify_now(self, interaction: discord.Interaction, button: discord.ui.Button):
        role_id = VERIFY_ROLE.get(str(interaction.guild_id))
        if not role_id:
            return await interaction.response.send_message("❌ Verify role set nahi hai!", ephemeral=True)
        role = interaction.guild.get_role(int(role_id))
        if not role:
            return await interaction.response.send_message("❌ Role nahi mila!", ephemeral=True)
        if role in interaction.user.roles:
            return await interaction.response.send_message("✅ Tu pehle se Verified hai!", ephemeral=True)
        await interaction.user.add_roles(role)
        await interaction.response.send_message(f"✅ Verified ho gaya! {role.mention} mil gaya!", ephemeral=True)

@bot.tree.command(name="verification", description="Verification panel bhejo - SS jaisa")
async def verification_cmd(interaction: discord.Interaction, role: discord.Role):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ Only Admin!", ephemeral=True)
    VERIFY_ROLE[str(interaction.guild_id)] = role.id
    await interaction.response.defer(ephemeral=True)
    embed = discord.Embed(title="Server Verification Required", description=f"Welcome to **{interaction.guild.name}** server!\n\nTo access all channels and features, you need to verify yourself first.\n\n**Choose your verification method:**\n**Quick Verification**\nInstant access with one click! Perfect for trusted users.\n\n**What happens after verification?**\n• Access to all server channels\n• Ability to chat and participate\n• **Verified** role assigned", color=0x2B2D31)
    embed.set_footer(text="Verification panel")
    await interaction.channel.send(embed=embed, view=VerifyView())
    await interaction.followup.send("✅ Verification panel bhej diya!", ephemeral=True)

# ============ SAY + AUTORESPONDER ============
@bot.tree.command(name="say", description="Bot se kuch bulwao")
async def say_cmd(interaction: discord.Interaction, message: str):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ Only Admin!", ephemeral=True)
    await interaction.response.send_message("✅ Bhej diya!", ephemeral=True)
    await interaction.channel.send(message)

@bot.tree.command(name="autoresponder", description="Auto reply add karo - jaise hi likhe to hi")
async def autoresponder_cmd(interaction: discord.Interaction, trigger: str, reply: str):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ Only Admin!", ephemeral=True)
    key = str(interaction.guild_id)
    if key not in AUTO_RESPONSES:
        AUTO_RESPONSES[key] = {}
    AUTO_RESPONSES[key][trigger.lower()] = reply
    await interaction.response.send_message(f"✅ Auto Responder add ho gaya!\nJab koi **{trigger}** likhega to bot bolega: **{reply}**", ephemeral=True)

# ============ TICKET - CATEGORY WALA - SS JAISE ============
class TicketSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="BUY RANKS", description="Purchase a rank", emoji="💎"),
            discord.SelectOption(label="STAFF APPLY", description="Apply for Staff", emoji="🛡️"),
            discord.SelectOption(label="MEDIA APPLY", description="Apply for Media / Creator", emoji="🎥"),
            discord.SelectOption(label="INVESTMENT", description="Invest in the server", emoji="💰"),
            discord.SelectOption(label="REPORT PLAYER/STAFF", description="Report a Player or Staff", emoji="🚨"),
        ]
        super().__init__(placeholder="Select a category to open a ticket...", options=options, custom_id="ticket_select")
    async def callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        cat_name = self.values[0]
        overwrites = {guild.default_role: discord.PermissionOverwrite(view_channel=False), interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)}
        ch = await guild.create_text_channel(f"ticket-{interaction.user.name}-{cat_name.lower().replace(' ', '-')[:10]}", overwrites=overwrites)
        embed = discord.Embed(title=f"🎫 Ticket - {cat_name}", description=f"{interaction.user.mention} ne **{cat_name}** ke liye ticket khola hai.\n\nPlease be clear and provide proof.\nSupport Team will reply soon.", color=0xFF0000)
        await ch.send(embed=embed)
        await interaction.response.send_message(f"✅ Ticket ban gaya: {ch.mention}", ephemeral=True)

class TicketPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketSelect())

@bot.tree.command(name="ticket", description="Ticket panel bhejo")
async def ticket_cmd(interaction: discord.Interaction, channel: discord.TextChannel):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ Only Admin!", ephemeral=True)
    await interaction.response.defer(ephemeral=True)
    embed = discord.Embed(title="🎫 GHOSTMC | TICKET SYSTEM", description="Select a category below to open a private ticket.\n\n💎 **1. BUY RANKS** - Purchase a rank\n🛡️ **2. STAFF APPLY** - Apply for Staff\n🎥 **3. MEDIA APPLY** - Apply for Media / Creator\n💰 **4. INVESTMENT** - Invest in the server\n🚨 **5. REPORT PLAYER/STAFF** - Report a Player or Staff\n\n*Please be clear and provide proof when opening a ticket.*\n\nSupport Team will reply soon", color=0x2B2D31)
    await channel.send(embed=embed, view=TicketPanelView())
    await interaction.followup.send(f"✅ Ticket panel {channel.mention} me bhej diya!", ephemeral=True)

# ============ LEVELING ============
@bot.tree.command(name="setlevelchannel", description="Level Up channel set karo")
async def setlevelchannel_cmd(interaction: discord.Interaction, channel: discord.TextChannel):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ Only Admin!", ephemeral=True)
    LEVEL_CHANNEL[str(interaction.guild_id)] = channel.id
    await interaction.response.send_message(f"✅ Level Up ab {channel.mention} me jayega!", ephemeral=True)

@bot.tree.command(name="rank", description="Apna level dekho")
async def rank_cmd(interaction: discord.Interaction, member: discord.Member = None):
    member = member or interaction.user
    data = load_levels()
    key = f"{interaction.guild_id}_{member.id}"
    xp = data.get(key, 0)
    level, to_next = get_level(xp)
    await interaction.response.send_message(f"🏆 **{member.display_name}** - Level **{level}** | XP: **{xp}** | Next: **{to_next} XP**")

# ============ GIVEAWAY ============
@bot.tree.command(name="giveaway", description="Giveaway start karo")
async def giveaway_cmd(interaction: discord.Interaction, prize: str, winners: int = 1, minutes: int = 1):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ Only Admin!", ephemeral=True)
    embed = discord.Embed(title="🎉 GIVEAWAY 🎉", description=f"**Prize:** {prize}\n**Winners:** {winners}\n**Ends in:** {minutes} min\n\n🎉 pe react karo!", color=0xFF00FF)
    await interaction.response.send_message("Giveaway start ho gaya!")
    msg = await interaction.channel.send(embed=embed)
    await msg.add_reaction("🎉")
    await asyncio.sleep(minutes * 60)
    msg = await interaction.channel.fetch_message(msg.id)
    users = []
    for r in msg.reactions:
        if str(r.emoji) == "🎉":
            async for u in r.users():
                if not u.bot:
                    users.append(u)
    if not users:
        return await interaction.channel.send("Koi winner nahi 😪")
    chosen = random.sample(users, min(winners, len(users)))
    await interaction.channel.send(f"🎉 Congrats {', '.join([u.mention for u in chosen])}! Tumne **{prize}** jeeta!\n📩 **Claim karne ke liye /ticket banao, warna prize nahi milega!**")

@bot.tree.command(name="reroll", description="Giveaway dobara draw karo")
async def reroll_cmd(interaction: discord.Interaction, message_id: str):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ Only Admin!", ephemeral=True)
    try:
        msg = await interaction.channel.fetch_message(int(message_id))
    except:
        return await interaction.response.send_message("Message ID galat hai!", ephemeral=True)
    users = []
    for r in msg.reactions:
        if str(r.emoji) == "🎉":
            async for u in r.users():
                if not u.bot:
                    users.append(u)
    if not users:
        return await interaction.response.send_message("Koi user nahi mila!", ephemeral=True)
    winner = random.choice(users)
    await interaction.response.send_message(f"🎉 **REROLL!** Naya winner {winner.mention}!\n📩 Claim karne ke liye /ticket banao!")

# ============ ON MESSAGE - AUTORESPONDER + LEVEL ============
@bot.event
async def on_message(message):
    if message.author.bot or not message.guild:
        return
    guild_responses = AUTO_RESPONSES.get(str(message.guild.id), {})
    low = message.content.lower()
    if low in guild_responses:
        await message.channel.send(guild_responses[low])
        return
    data = load_levels()
    key = f"{message.guild.id}_{message.author.id}"
    old_xp = data.get(key, 0)
    old_level, _ = get_level(old_xp)
    new_xp = old_xp + random.randint(5, 15)
    data[key] = new_xp
    save_levels(data)
    new_level, to_next = get_level(new_xp)
    if new_level > old_level:
        ch_id = LEVEL_CHANNEL.get(str(message.guild.id))
        if ch_id:
            ch = message.guild.get_channel(int(ch_id))
            if ch:
                card = make_card(message.author, "LEVEL UP", "", f"Level {new_level}")
                file = discord.File(card, filename="level.png")
                embed = discord.Embed(title=f"Level {new_level}!", description=f"Keep going, {message.author.mention}.\n{to_next} XP to the next level", color=0xFF0000)
                embed.set_image(url="attachment://level.png")
                await ch.send(embed=embed, file=file)
    await bot.process_commands(message)

bot.run(TOKEN)
