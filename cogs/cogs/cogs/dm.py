import discord
from discord.ext import commands
from discord import app_commands
import asyncio

class DM(commands.Cog):
    def __init__(self, bot): self.bot = bot
    @app_commands.command(name="dm-all", description="Server ke sabhi members ko DM karo")
    @app_commands.checks.has_permissions(administrator=True)
    async def dm_all(self, interaction: discord.Interaction, message: str):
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

async def setup(bot):
    await bot.add_cog(DM(bot))
