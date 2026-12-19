import discord
from discord.ext import commands
from discord import app_commands

class AutoRole(commands.Cog):
    def __init__(self, bot): self.bot = bot
    @app_commands.command(name="setup-autorole", description="Jo banda join kare use auto role milega")
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_autorole(self, interaction: discord.Interaction, role: discord.Role):
        settings = self.bot.load_settings()
        gid = str(interaction.guild.id)
        if gid not in settings: settings[gid] = {}
        settings[gid]["autorole"] = role.id
        self.bot.save_settings(settings)
        await interaction.response.send_message(f"AutoRole set: {role.mention}", ephemeral=True)

    @commands.Cog.listener()
    async def on_member_join(self, member):
        settings = self.bot.load_settings()
        g = settings.get(str(member.guild.id), {})
        role = member.guild.get_role(g.get("autorole", 0))
        if role:
            try: await member.add_roles(role)
            except: pass

async def setup(bot):
    await bot.add_cog(AutoRole(bot))
