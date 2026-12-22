
import discord
from discord.ext import commands
from discord import app_commands
import os, json, asyncio
from dotenv import load_dotenv
import json, random, io, os
from PIL import Image, ImageDraw, ImageFont

load_dotenv()
TOKEN = os.getenv("TOKEN")
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

def load_settings():
    try:
        with open("settings.json", "r") as f:
            return json.load(f)
    except:
        return {}
def save_settings(data):
    with open("settings.json", "w") as f:
        json.dump(data, f, indent=4)

bot.load_settings = load_settings
bot.save_settings = save_settings

# ---------- VERIFY BUTTON ----------
class VerifyButton(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="✅ Verify", style=discord.ButtonStyle.green, custom_id="verify_btn")
    async def verify(self, interaction: discord.Interaction, button: discord.ui.Button):
        settings = load_settings()
        g = settings.get(str(interaction.guild.id), {})
        v_role = interaction.guild.get_role(g.get("verified_role"))
        u_role = interaction.guild.get_role(g.get("unverified_role"))
        if not v_role:
            return await interaction.response.send_message("Verified role set nahi hai! Admin /setup-verify use kare.", ephemeral=True)
        await interaction.user.add_roles(v_role)
        if u_role and u_role in interaction.user.roles:
            await interaction.user.remove_roles(u_role)
        await interaction.response.send_message(f"✅ {interaction.user.mention} Verified ho gaye!", ephemeral=True)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} - GHOST BOT ONLINE")
    bot.add_view(VerifyButton())
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} commands")
    except Exception as e:
        print(e)

# ---------- VERIFY SETUP ----------
@bot.tree.command(name="setup-verify", description="Verify system setup karo")
@app_commands.checks.has_permissions(administrator=True)
async def setup_verify(interaction: discord.Interaction, channel: discord.TextChannel, verified_role: discord.Role, unverified_role: discord.Role):
    settings = load_settings()
    gid = str(interaction.guild.id)
    if gid not in settings: settings[gid] = {}
    settings[gid].update({"verify_channel": channel.id, "verified_role": verified_role.id, "unverified_role": unverified_role.id})
    save_settings(settings)
    embed = discord.Embed(title="🔒 VERIFICATION", description="Neeche Verify button dabao aur Verified ho jao!", color=0x00ff00)
    await channel.send(embed=embed, view=VerifyButton())
    await interaction.response.send_message(f"Verify setup ho gaya!", ephemeral=True)

@bot.tree.command(name="verify", description="Khud ko verify karo")
async def verify_cmd(interaction: discord.Interaction):
    settings = load_settings()
    g = settings.get(str(interaction.guild.id), {})
    v_role = interaction.guild.get_role(g.get("verified_role"))
    if v_role:
        await interaction.user.add_roles(v_role)
        await interaction.response.send_message("✅ Verified!", ephemeral=True)
    else:
        await interaction.response.send_message("Setup nahi hua hai.", ephemeral=True)

# ---------- WELCOME ----------
@bot.tree.command(name="setup-welcome", description="Welcome channel, message aur image set karo")
@app_commands.checks.has_permissions(administrator=True)
async def setup_welcome(interaction: discord.Interaction, channel: discord.TextChannel, message: str, image: discord.Attachment = None):
    settings = load_settings()
    gid = str(interaction.guild.id)
    if gid not in settings: settings[gid] = {}
    settings[gid]["welcome_channel"] = channel.id
    settings[gid]["welcome_message"] = message
    if image:
        settings[gid]["welcome_image"] = image.url
    save_settings(settings)
    await interaction.response.send_message(f"Welcome set ho gaya! Channel: {channel.mention}", ephemeral=True)

# ---------- SAY ----------
@bot.tree.command(name="say", description="Bot se kisi channel me message bhijwao")
@app_commands.checks.has_permissions(administrator=True)
async def say(interaction: discord.Interaction, channel: discord.TextChannel, message: str, image: discord.Attachment = None):
    embed = discord.Embed(description=message, color=0x2b2d31)
    if image:
        embed.set_image(url=image.url)
    await channel.send(embed=embed)
    await interaction.response.send_message(f"Message {channel.mention} me bhej diya!", ephemeral=True)

# ---------- AUTORESPONDER ----------
@bot.tree.command(name="autoresponder-add", description="Auto reply add karo")
@app_commands.checks.has_permissions(administrator=True)
async def ar_add(interaction: discord.Interaction, trigger: str, reply: str):
    settings = load_settings()
    gid = str(interaction.guild.id)
    if gid not in settings: settings[gid] = {}
    if "autoresponder" not in settings[gid]: settings[gid]["autoresponder"] = {}
    settings[gid]["autoresponder"][trigger.lower()] = reply
    save_settings(settings)
    await interaction.response.send_message(f"Add ho gaya: {trigger} -> {reply}", ephemeral=True)

@bot.tree.command(name="autoresponder-remove", description="Auto reply hatao")
@app_commands.checks.has_permissions(administrator=True)
async def ar_remove(interaction: discord.Interaction, trigger: str):
    settings = load_settings()
    gid = str(interaction.guild.id)
    if gid in settings and trigger.lower() in settings[gid].get("autoresponder", {}):
        del settings[gid]["autoresponder"][trigger.lower()]
        save_settings(settings)
        await interaction.response.send_message(f"{trigger} hata diya", ephemeral=True)
    else:
        await interaction.response.send_message("Ye trigger mila nahi", ephemeral=True)

# ---------- DM ALL ----------
@bot.tree.command(name="dm-all", description="Server ke sabhi members ko DM karo")
@app_commands.checks.has_permissions(administrator=True)
async def dm_all(interaction: discord.Interaction, message: str):
    await interaction.response.send_message("DM bhejna start kar diya...", ephemeral=True)
    count = 0
    for m in interaction.guild.members:
        if m.bot: continue
        try:
            await m.send(message)
            count += 1
            await asyncio.sleep(1)
        except: pass
    await interaction.followup.send(f"Ho gaya! {count} logo ko DM bhej diya.", ephemeral=True)

# ---------- AUTOROLE ----------
@bot.tree.command(name="setup-autorole", description="Jo banda join kare use auto role milega")
@app_commands.checks.has_permissions(administrator=True)
async def setup_autorole(interaction: discord.Interaction, role: discord.Role):
    settings = load_settings()
    gid = str(interaction.guild.id)
    if gid not in settings: settings[gid] = {}
    settings[gid]["autorole"] = role.id
    save_settings(settings)
    await interaction.response.send_message(f"AutoRole set: {role.mention}", ephemeral=True)

# ---------- EVENTS ----------
@bot.event
async def on_member_join(member):
    settings = load_settings()
    g = settings.get(str(member.guild.id), {})
    # Autorole
    role = member.guild.get_role(g.get("autorole", 0))
    if role:
        try: await member.add_roles(role)
        except: pass
    # Welcome
    ch = member.guild.get_channel(g.get("welcome_channel", 0))
    if not ch: return
    msg = g.get("welcome_message", "Welcome {user} to {server}!").replace("{user}", member.mention).replace("{server}", member.guild.name)
    embed = discord.Embed(title=f"Welcome {member.name} 👋", description=msg, color=0x2b2d31)
    embed.set_thumbnail(url=member.display_avatar.url)
    if g.get("welcome_image"):
        embed.set_image(url=g["welcome_image"])
    await ch.send(content=member.mention, embed=embed)

@bot.event
async def on_message(message):
    if message.author.bot or not message.guild: return
    settings = load_settings()
    g = settings.get(str(message.guild.id), {})
    for trig, rep in g.get("autoresponder", {}).items():
        if trig.lower() in message.content.lower():
            await message.channel.send(rep)
            break

# ---------------- GHOSTMC TICKET SYSTEM PRO ----------------
IMAGE_URL = ""

# --- Claim / Delete Buttons ---
class TicketButtons(discord.ui.View):
    def __init__(self, owner_id):
        super().__init__(timeout=None)
        self.owner_id = owner_id

    @discord.ui.button(label="Claim Ticket", style=discord.ButtonStyle.green, emoji="✋", custom_id="ticket_claim")
    async def claim(self, interaction: discord.Interaction, button: discord.ui.Button):
        settings = load_settings()
        staff_role = interaction.guild.get_role(settings.get(str(interaction.guild.id), {}).get("staff_role", 0))
        if staff_role not in interaction.user.roles and not interaction.user.guild_permissions.administrator:
            return await interaction.response.send_message("Only Staff can claim this ticket!", ephemeral=True)

        button.disabled = True
        button.label = f"Claimed by {interaction.user.name}"
        await interaction.message.edit(view=self)

        # DM to ticket owner
        try:
            user = await interaction.client.fetch_user(self.owner_id)
            await user.send(embed=discord.Embed(
                title="✅ Ticket Claimed - GHOSTMC",
                description=f"Your ticket **{interaction.channel.name}** has been claimed by **{interaction.user.mention}**.\nThey will reply to you soon.",
                color=0x00FF00
            ))
        except: pass
        await interaction.response.send_message(f"{interaction.user.mention} claimed this ticket.", ephemeral=False)

    @discord.ui.button(label="Close & Delete", style=discord.ButtonStyle.red, emoji="🗑️", custom_id="ticket_delete")
    async def delete(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("Ticket will be deleted in 5 seconds...", ephemeral=False)
        # DM to ticket owner
        try:
            user = await interaction.client.fetch_user(self.owner_id)
            await user.send(embed=discord.Embed(
                title="🔒 Ticket Closed - GHOSTMC",
                description=f"Your ticket **{interaction.channel.name}** has been closed by **{interaction.user.mention}**.\nIf you need more help, open a new ticket.",
                color=0xFF0000
            ))
        except: pass
        await asyncio.sleep(5)
        await interaction.channel.delete()

# --- Ticket Select Menu ---
class TicketSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="BUY RANKS", description="Purchase a rank", emoji="💎"),
            discord.SelectOption(label="STAFF APPLY", description="Apply for Staff", emoji="🛡️"),
            discord.SelectOption(label="MEDIA APPLY", description="Apply for Media / Creator", emoji="🎥"),
            discord.SelectOption(label="INVESTMENT", description="Invest in the server", emoji="💰"),
            discord.SelectOption(label="REPORT PLAYER/STAFF", description="Report a Player or Staff", emoji="🚨"),
        ]
        super().__init__(placeholder="Select a category to open a ticket...", options=options, custom_id="ghost_ticket_select")

    async def callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        # 1 TICKET AT A TIME - CHECK
        for ch in guild.text_channels:
            if ch.name.startswith("ticket-") and str(interaction.user.id) in ch.topic if ch.topic else False:
                return await interaction.response.send_message(f"You already have an open ticket: {ch.mention}\nPlease close it first to open a new one.", ephemeral=True)

        settings = load_settings()
        gid = str(guild.id)
        category_id = settings.get(gid, {}).get("ticket_category", 0)
        category = discord.utils.get(guild.categories, id=category_id) if category_id else None
        staff_role_id = settings.get(gid, {}).get("staff_role", 0)
        staff_role = guild.get_role(staff_role_id) if staff_role_id else None

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
        }
        if staff_role:
            overwrites[staff_role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)

        channel = await guild.create_text_channel(
            name=f"ticket-{self.values[0].lower().replace(' ', '-').replace('/', '')}-{interaction.user.name}",
            category=category, overwrites=overwrites, topic=str(interaction.user.id)
        )

        # Clean English Embed
        embed = discord.Embed(
            title=f"🎫 GHOSTMC | {self.values[0]}",
            description=f"Hello {interaction.user.mention}, welcome to **GHOSTMC Support**.\n\n"
                        f"**Category:** {self.values[0]}\n"
                        f"**Status:** Waiting for Staff\n\n"
                        f"Please describe your issue clearly and attach proof if needed.\nOur team will assist you shortly.",
            color=0xFF0000
        )
        embed.set_image(url=IMAGE_URL)
        embed.set_footer(text="GHOSTMC | Ticket System • Please be patient")
        await channel.send(embed=embed, view=TicketButtons(interaction.user.id))
        if staff_role:
            await channel.send(f"{staff_role.mention} New ticket opened!")

        # DM to creator
        try:
            await interaction.user.send(embed=discord.Embed(
                title="🎫 Ticket Created - GHOSTMC",
                description=f"Your ticket **{channel.name}** has been created successfully!\nCategory: **{self.values[0]}**\n\nClick here to open: {channel.mention}",
                color=0x00FF00
            ))
        except: pass

        await interaction.response.send_message(f"Your ticket has been created: {channel.mention}", ephemeral=True)

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketSelect())
@bot.tree.command(name="ticket", description="Send ticket panel")
async def ticket(interaction: discord.Interaction, channel: discord.TextChannel):
    if not interaction.user.guild_permissions.administrator:
        return await interaction.response.send_message("Only Admin can use this!", ephemeral=True)
    embed = discord.Embed(
        title="🎫 GHOSTMC | TICKET SYSTEM",
        description="**Select a category below to open a private ticket.**\n\n"
                    "**💎 1. BUY RANKS** - Purchase a rank\n"
                    "**🛡️ 2. STAFF APPLY** - Apply for Staff\n"
                    "**🎥 3. MEDIA APPLY** - Apply for Media / Creator\n"
                    "**💰 4. INVESTMENT** - Invest in the server\n"
                    "**🚨 5. REPORT PLAYER/STAFF** - Report a Player or Staff\n\n"
                    "*Please be clear and provide proof when opening a ticket.*",
        color=0xFF0000
    )
    embed.set_image(url=IMAGE_URL)
    embed.set_footer(text="GHOSTMC | Support Team will reply soon")
    await channel.send(embed=embed, view=TicketView())
    await interaction.response.send_message(f"Ticket panel sent to {channel.mention}", ephemeral=True)
# ---------------- TICKET SYSTEM END ----------------

# ============ LEVEL SYSTEM ============
LEVEL_FILE = "levels.json"
LEVEL_CHANNEL = {}  # guild_id : channel_id

def load_levels():
    if os.path.exists(LEVEL_FILE):
        with open(LEVEL_FILE, "r") as f:
            return json.load(f)
    return {}

def save_levels(data):
    with open(LEVEL_FILE, "w") as f:
        json.dump(data, f)

def get_level(xp):
    # Har level ke liye 100 XP zyada chahiye
    level = 1
    need = 100
    while xp >= need:
        xp -= need
        level += 1
        need += 100
    return level, need - xp

def make_level_card(member, level):
    # 900x300 wali image, jaisi screenshot me hai
    W, H = 900, 300
    img = Image.new("RGB", (W, H), (30, 10, 10))
    draw = ImageDraw.Draw(img, "RGBA")

    # Red glow background
    for i in range(60):
        draw.ellipse([-100-i*5, -100-i*5, W+100+i*5, H+100+i*5], outline=(180, 30, 30, 20))

    # Avatar circle
    try:
        import urllib.request
        avatar_bytes = urllib.request.urlopen(str(member.display_avatar.url)).read()
        avatar = Image.open(io.BytesIO(avatar_bytes)).convert("RGB").resize((180, 180))
    except:
        avatar = Image.new("RGB", (180, 180), (100, 100, 100))

    mask = Image.new("L", (180, 180), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 180, 180), fill=255)
    img.paste(avatar, (50, 60), mask)
    draw.ellipse((50, 60, 230, 240), outline=(255, 255, 255), width=5)

    # Text
    try:
        font_small = ImageFont.truetype("arial.ttf", 30)
        font_big = ImageFont.truetype("arialbd.ttf", 70)
        font_name = ImageFont.truetype("arial.ttf", 32)
    except:
        font_small = ImageFont.load_default()
        font_big = ImageFont.load_default()
        font_name = ImageFont.load_default()

    draw.text((280, 60), "LEVEL UP", font=font_small, fill=(255, 200, 200))
    draw.text((280, 100), f"Level {level}", font=font_big, fill=(255, 255, 255))
    draw.text((280, 200), str(member.display_name)[:20], font=font_name, fill=(255, 255, 255))

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

@bot.tree.command(name="setlevelchannel", description="Level up message kis channel me jayega, ye set karo")
async def setlevelchannel(interaction: discord.Interaction, channel: discord.TextChannel):
    if not interaction.user.guild_permissions.administrator:
        return await interaction.response.send_message("Only Admin!", ephemeral=True)
    LEVEL_CHANNEL[str(interaction.guild_id)] = channel.id
    await interaction.response.send_message(f"✅ Level Up message ab {channel.mention} me jayega!", ephemeral=True)

@bot.tree.command(name="rank", description="Apna level dekho")
async def rank(interaction: discord.Interaction, member: discord.Member = None):
    member = member or interaction.user
    data = load_levels()
    key = f"{interaction.guild_id}_{member.id}"
    xp = data.get(key, 0)
    level, to_next = get_level(xp)
    await interaction.response.send_message(f"🏆 **{member.display_name}** - Level **{level}** | XP: **{xp}** | Next level me **{to_next} XP** baki hai")

@bot.event
async def on_message(message):
        if message.author.bot or not message.guild: return

    # ANTI LINK
    if ANTI_LINK and not is_mod(message.author):
        if "discord.gg/" in message.content or "discord.com/invite/" in message.content:
            await message.delete()
            await message.channel.send(f"{message.author.mention} ❌ DC Link bhejna mana hai!", delete_after=5)
            return
    # ANTI GALI
    if ANTI_GALI and not is_mod(message.author):
        for w in BAD_WORDS:
            if w in message.content.lower():
                await message.delete()
                try: await message.author.timeout(discord.utils.utcnow() + datetime.timedelta(minutes=10), reason="Gali di")
                except: pass
                await message.channel.send(f"{message.author.mention} 🤬 Gali mat de! 10 min timeout!", delete_after=10)
                return

    # XP dena - har message pe 5-15 XP
    data = load_levels()
    key = f"{message.guild.id}_{message.author.id}"
    old_xp = data.get(key, 0)
    old_level, _ = get_level(old_xp)

    new_xp = old_xp + random.randint(5, 15)
    data[key] = new_xp
    save_levels(data)

    new_level, to_next = get_level(new_xp)

    # Agar level up hua to sirf set wale channel me bhejo
    if new_level > old_level:
        ch_id = LEVEL_CHANNEL.get(str(message.guild.id))
        if ch_id:
            ch = message.guild.get_channel(ch_id)
            if ch:
                card = make_level_card(message.author, new_level)
                file = discord.File(card, filename="level.png")
                embed = discord.Embed(
                    title=f"Level {new_level}!",
                    description=f"Keep going, {message.author.mention}.\n{to_next} XP to the next level",
                    color=0xFF0000
                )
                embed.set_image(url="attachment://level.png")
                await ch.send(embed=embed, file=file)

    await bot.process_commands(message)
    # ============ GIVEAWAY + MODERATION - ALL IN ONE ============
import asyncio, random, datetime

# --- CONFIG: Yahan apni ID daal ---
OWNER_IDS = [123456789012345678]  # Apni Discord ID
MOD_ROLE_IDS = [123456789012345678]  # Mod Role ki ID

BAD_WORDS = ["bc", "mc", "bkl", "madarchod", "behenchod", "chutiya", "gandu", "laude", "randi"]
ANTI_GALI = True
ANTI_LINK = True

def is_mod(member):
    if member.id in OWNER_IDS: return True
    for r in getattr(member, "roles", []):
        if r.id in MOD_ROLE_IDS: return True
    return False

# --- KICK / BAN / TIMEOUT / CLEAR - Sirf Mod kar payega ---
@bot.tree.command(name="kick", description="Kick karo - Only Mod")
async def kick(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason"):
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Tu Mod nahi hai, ye sirf Mod ke liye hai!", ephemeral=True)
    await member.kick(reason=reason)
    await interaction.response.send_message(f"👢 {member.mention} ko kick kar diya!")

@bot.tree.command(name="ban", description="Ban karo - Only Mod")
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason"):
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Tu Mod nahi hai!", ephemeral=True)
    await member.ban(reason=reason)
    await interaction.response.send_message(f"🔨 {member.mention} ko ban kar diya!")

@bot.tree.command(name="timeout", description="Timeout do - Only Mod")
async def timeout(interaction: discord.Interaction, member: discord.Member, minutes: int = 10):
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Tu Mod nahi hai!", ephemeral=True)
    await member.timeout(discord.utils.utcnow() + datetime.timedelta(minutes=minutes))
    await interaction.response.send_message(f"⏰ {member.mention} ko {minutes} min timeout!")

@bot.tree.command(name="untimeout", description="Timeout hatao - Only Mod")
async def untimeout(interaction: discord.Interaction, member: discord.Member):
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Tu Mod nahi hai!", ephemeral=True)
    await member.timeout(None)
    await interaction.response.send_message(f"✅ {member.mention} ka timeout hata diya!")

@bot.tree.command(name="clear", description="Messages delete - Only Mod")
async def clear(interaction: discord.Interaction, amount: int = 10):
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Tu Mod nahi hai!", ephemeral=True)
    await interaction.response.defer(ephemeral=True)
    await interaction.channel.purge(limit=amount)
    await interaction.followup.send(f"🧹 {amount} messages delete kar diye!", ephemeral=True)

# ============ 318 SE NEECHE - BINA IMPORT WALA ============
# --- CONFIG ---
OWNER_IDS = [123456789012345678]
MOD_ROLE_IDS = [123456789012345678]
LEVEL_CHANNEL_ID = 0
BAD_WORDS = ["bc", "mc", "bkl", "madarchod", "behenchod", "chutiya", "gandu", "laude", "randi"]
ANTI_GALI = True
ANTI_LINK = True
LEVEL_FILE = "levels.json"
LEVEL_CHANNEL = {}

def is_mod(member):
    if member.id in OWNER_IDS:
        return True
    for r in getattr(member, "roles", []):
        if r.id in MOD_ROLE_IDS:
            return True
    return False

# --- LEVEL SYSTEM ---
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

def make_level_card(member, level):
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
    draw.text((280, 60), "LEVEL UP", font=f_small, fill=(255, 200, 200))
    draw.text((280, 100), f"Level {level}", font=f_big, fill=(255, 255, 255))
    draw.text((280, 200), str(member.display_name)[:20], font=f_name, fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

@bot.tree.command(name="setlevelchannel", description="Level Up channel set karo")
async def setlevelchannel(interaction: discord.Interaction, channel: discord.TextChannel):
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Only Mod!", ephemeral=True)
    LEVEL_CHANNEL[str(interaction.guild_id)] = channel.id
    await interaction.response.send_message(f"✅ Level Up ab {channel.mention} me jayega!", ephemeral=True)

@bot.tree.command(name="rank", description="Apna level dekho")
async def rank(interaction: discord.Interaction, member: discord.Member = None):
    member = member or interaction.user
    data = load_levels()
    key = f"{interaction.guild_id}_{member.id}"
    xp = data.get(key, 0)
    level, to_next = get_level(xp)
    await interaction.response.send_message(f"🏆 **{member.display_name}** - Level **{level}** | XP: **{xp}** | Next: **{to_next} XP**")

# --- MODERATION ---
@bot.tree.command(name="kick", description="Kick karo - Only Mod")
async def kick(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason"):
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Tu Mod nahi hai!", ephemeral=True)
    await member.kick(reason=reason)
    await interaction.response.send_message(f"👢 {member.mention} ko kick kar diya!")

@bot.tree.command(name="ban", description="Ban karo - Only Mod")
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason"):
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Tu Mod nahi hai!", ephemeral=True)
    await member.ban(reason=reason)
    await interaction.response.send_message(f"🔨 {member.mention} ko ban kar diya!")

@bot.tree.command(name="timeout", description="Timeout do - Only Mod")
async def timeout(interaction: discord.Interaction, member: discord.Member, minutes: int = 10):
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Tu Mod nahi hai!", ephemeral=True)
    await member.timeout(discord.utils.utcnow() + datetime.timedelta(minutes=minutes))
    await interaction.response.send_message(f"⏰ {member.mention} ko {minutes} min timeout!")

@bot.tree.command(name="untimeout", description="Timeout hatao - Only Mod")
async def untimeout(interaction: discord.Interaction, member: discord.Member):
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Tu Mod nahi hai!", ephemeral=True)
    await member.timeout(None)
    await interaction.response.send_message(f"✅ {member.mention} ka timeout hata diya!")

@bot.tree.command(name="clear", description="Messages delete - Only Mod")
async def clear(interaction: discord.Interaction, amount: int = 10):
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Tu Mod nahi hai!", ephemeral=True)
    await interaction.response.defer(ephemeral=True)
    await interaction.channel.purge(limit=amount)
    await interaction.followup.send(f"🧹 {amount} messages delete!", ephemeral=True)

@bot.tree.command(name="antimessage", description="Anti Gali ON/OFF karo")
async def antimessage(interaction: discord.Interaction, mode: str):
    global ANTI_GALI
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Only Mod!", ephemeral=True)
    if mode.lower() == "on":
        ANTI_GALI = True
    else:
        ANTI_GALI = False
    await interaction.response.send_message(f"🛡️ Anti-Gali ab **{mode.upper()}** hai!")

# --- GIVEAWAY ---
@bot.tree.command(name="giveaway", description="Giveaway start karo")
async def giveaway(interaction: discord.Interaction, prize: str, winners: int = 1, minutes: int = 1):
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Only Mod!", ephemeral=True)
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
async def reroll(interaction: discord.Interaction, message_id: str):
    if not is_mod(interaction.user):
        return await interaction.response.send_message("❌ Only Mod!", ephemeral=True)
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

# --- ANTI NUKE ---
@bot.event
async def on_guild_channel_delete(channel):
    try:
        async for entry in channel.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_delete):
            if entry.user.bot or is_mod(entry.user):
                return
            try:
                await entry.user.ban(reason="Anti-Nuke: Channel Delete")
                if channel.guild.system_channel:
                    await channel.guild.system_channel.send(f"🛡️ Anti-Nuke: {entry.user.mention} ne channel delete kiya, ban kar diya!")
            except:
                pass
    except:
        pass

# --- ON MESSAGE - ANTI + LEVEL ---
@bot.event
async def on_message(message):
    if message.author.bot or not message.guild:
        return
    if ANTI_LINK and not is_mod(message.author):
        if "discord.gg/" in message.content or "discord.com/invite/" in message.content:
            await message.delete()
            await message.channel.send(f"{message.author.mention} ❌ DC Link bhejna mana hai!", delete_after=5)
            return
    if ANTI_GALI and not is_mod(message.author):
        for w in BAD_WORDS:
            if w in message.content.lower():
                await message.delete()
                try:
                    await message.author.timeout(discord.utils.utcnow() + datetime.timedelta(minutes=10), reason="Gali di")
                except:
                    pass
                await message.channel.send(f"{message.author.mention} 🤬 Gali mat de! 10 min timeout!", delete_after=10)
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
        ch_id = LEVEL_CHANNEL.get(str(message.guild.id)) or LEVEL_CHANNEL_ID
        if ch_id:
            ch = message.guild.get_channel(int(ch_id))
            if ch:
                card = make_level_card(message.author, new_level)
                file = discord.File(card, filename="level.png")
                embed = discord.Embed(title=f"Level {new_level}!", description=f"Keep going, {message.author.mention}.\n{to_next} XP to the next level", color=0xFF0000)
                embed.set_image(url="attachment://level.png")
                await ch.send(embed=embed, file=file)
    await bot.process_commands(message)

bot.run(TOKEN)
