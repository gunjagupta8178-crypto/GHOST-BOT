import discord
from discord.ext import commands
from discord import app_commands

class Welcome(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="setup-welcome", description="Welcome channel, message aur image set karo")
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_welcome(self, interaction: discord.Interaction, channel: discord.TextChannel, message: str, image: discord.Attachment = None):
        settings = self.bot.load_settings()
        gid = str(interaction.guild.id)
        if gid not in settings: settings[gid] = {}
        settings[gid]["welcome_channel"] = channel.id
        settings[gid]["welcome_message"] = message
        if image:
            settings[gid]["welcome_image"] = image.url
        self.bot.save_settings(settings)
        await interaction.response.send_message(f"Welcome set ho gaya! Channel: {channel.mention}", ephemeral=True)

    @commands.Cog.listener()
    async def on_member_join(self, member):
        settings = self.bot.load_settings()
        g = settings.get(str(member.guild.id), {})
        ch = member.guild.get_channel(g.get("welcome_channel", 0))
        if not ch: return
        msg = g.get("welcome_message", "Welcome {user} to {server}!").replace("{user}", member.mention).replace("{server}", member.guild.name)
        embed = discord.Embed(title=f"Welcome {member.name} 👋", description=msg, color=0x2b2d31)
        embed.set_thumbnail(url=member.display_avatar.url)
        if g.get("welcome_image"):
            embed.set_image(url=g["welcome_image"])
        await ch.send(content=member.mention, embed=embed)

async def setup(bot):
    await bot.add_cog(Welcome(bot))
