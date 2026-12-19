
import discord
from discord.ext import commands
from discord import app_commands
import os, json, asyncio
from dotenv import load_dotenv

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

bot.run(TOKEN)
