import discord
from discord.ext import commands
from discord import app_commands

class Say(commands.Cog):
    def __init__(self, bot): self.bot = bot
    @app_commands.command(name="say", description="Bot se kisi channel me message bhijwao")
    @app_commands.checks.has_permissions(administrator=True)
    async def say(self, interaction: discord.Interaction, channel: discord.TextChannel, message: str, image: discord.Attachment = None):
        embed = discord.Embed(description=message, color=0x2b2d31)
        if image:
            embed.set_image(url=image.url)
        await channel.send(embed=embed)
        await interaction.response.send_message(f"Message {channel.mention} me bhej diya!", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Say(bot))
