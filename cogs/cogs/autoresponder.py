import discord
from discord.ext import commands
from discord import app_commands

class AutoResponder(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="autoresponder-add", description="Auto reply add karo")
    @app_commands.checks.has_permissions(administrator=True)
    async def add(self, interaction: discord.Interaction, trigger: str, reply: str):
        settings = self.bot.load_settings()
        gid = str(interaction.guild.id)
        if gid not in settings: settings[gid] = {}
        if "autoresponder" not in settings[gid]: settings[gid]["autoresponder"] = {}
        settings[gid]["autoresponder"][trigger.lower()] = reply
        self.bot.save_settings(settings)
        await interaction.response.send_message(f"Add ho gaya: {trigger} -> {reply}", ephemeral=True)

    @app_commands.command(name="autoresponder-remove", description="Auto reply hatao")
    @app_commands.checks.has_permissions(administrator=True)
    async def remove(self, interaction: discord.Interaction, trigger: str):
        settings = self.bot.load_settings()
        gid = str(interaction.guild.id)
        if gid in settings and trigger.lower() in settings[gid].get("autoresponder", {}):
            del settings[gid]["autoresponder"][trigger.lower()]
            self.bot.save_settings(settings)
            await interaction.response.send_message(f"{trigger} hata diya", ephemeral=True)
        else:
            await interaction.response.send_message("Ye trigger mila nahi", ephemeral=True)

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot or not message.guild: return
        settings = self.bot.load_settings()
        g = settings.get(str(message.guild.id), {})
        for trig, rep in g.get("autoresponder", {}).items():
            if trig.lower() in message.content.lower():
                await message.channel.send(rep)
                break

async def setup(bot):
    await bot.add_cog(AutoResponder(bot))
