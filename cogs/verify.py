import discord
from discord.ext import commands
from discord import app_commands

class VerifyButton(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="✅ Verify", style=discord.ButtonStyle.green, custom_id="verify_btn")
    async def verify(self, interaction: discord.Interaction, button: discord.ui.Button):
        settings = interaction.client.load_settings()
        g = settings.get(str(interaction.guild.id), {})
        v_role = interaction.guild.get_role(g.get("verified_role"))
        u_role = interaction.guild.get_role(g.get("unverified_role"))
        if not v_role:
            return await interaction.response.send_message("Verified role set nahi hai! Admin /setup-verify use kare.", ephemeral=True)
        await interaction.user.add_roles(v_role)
        if u_role and u_role in interaction.user.roles:
            await interaction.user.remove_roles(u_role)
        await interaction.response.send_message(f"✅ {interaction.user.mention} Verified ho gaye!", ephemeral=True)

class Verify(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="setup-verify", description="Verify system setup karo")
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_verify(self, interaction: discord.Interaction, channel: discord.TextChannel, verified_role: discord.Role, unverified_role: discord.Role):
        settings = self.bot.load_settings()
        gid = str(interaction.guild.id)
        if gid not in settings: settings[gid] = {}
        settings[gid].update({"verify_channel": channel.id, "verified_role": verified_role.id, "unverified_role": unverified_role.id})
        self.bot.save_settings(settings)
        embed = discord.Embed(title="🔒 VERIFICATION", description="Neeche Verify button dabao aur Verified ho jao!", color=0x00ff00)
        await channel.send(embed=embed, view=VerifyButton())
        await interaction.response.send_message(f"Verify setup ho gaya!", ephemeral=True)

    @app_commands.command(name="verify", description="Khud ko verify karo")
    async def verify_cmd(self, interaction: discord.Interaction):
        settings = self.bot.load_settings()
        g = settings.get(str(interaction.guild.id), {})
        v_role = interaction.guild.get_role(g.get("verified_role"))
        if v_role:
            await interaction.user.add_roles(v_role)
            await interaction.response.send_message("✅ Verified!", ephemeral=True)
        else:
            await interaction.response.send_message("Setup nahi hua hai.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Verify(bot))
    bot.add_view(VerifyButton())
