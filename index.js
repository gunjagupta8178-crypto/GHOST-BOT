const { Client, GatewayIntentBits, EmbedBuilder, ActionRowBuilder, StringSelectMenuBuilder, StringSelectMenuOptionBuilder, ButtonBuilder, ButtonStyle, PermissionsBitField, ChannelType } = require('discord.js');
require('dotenv').config();

const client = new Client({
  intents: [GatewayIntentBits.Guilds, GatewayIntentBits.GuildMessages, GatewayIntentBits.MessageContent, GatewayIntentBits.GuildMembers]
});

client.once('ready', async () => {
  console.log(`✅ Logged in as ${client.user.tag}`);
  const data = [{ name: 'ticket', description: 'Ticket system', options: [{ name: 'setup', description: 'Is channel me ticket panel lagao', type: 1 }] }];
  for (const guild of client.guilds.cache.values()) {
    await guild.commands.set(data);
  }
  console.log('✅ /ticket setup ready');
});

client.on('guildCreate', async guild => {
  const data = [{ name: 'ticket', description: 'Ticket system', options: [{ name: 'setup', description: 'Is channel me ticket panel lagao', type: 1 }] }];
  await guild.commands.set(data);
});

// --- !ping wala part ---
client.on('messageCreate', async message => {
  if (message.author.bot) return;
  if (message.content === '!ping') {
    const sent = await message.reply('Pinging...');
    await sent.edit(`🏓 Pong! **${client.ws.ping}ms**`);
  }
  if (message.content === '!hello') {
    message.reply(`Hello ${message.author} 👋`);
  }
});

client.on('interactionCreate', async interaction => {
  if (interaction.isChatInputCommand() && interaction.commandName === 'ticket') {
    const embed = new EmbedBuilder()
      .setTitle('⚡ POWERMC | SUPPORT CENTER')
      .setDescription('**🛠️ PLAYER SUPPORT**\n\nHaving an issue or need help? Open a ticket and tell our team what\'s going on. We\'re here to help!\n\n**💎 RANK PURCHASE**\n\nWant to purchase a rank? Open a ticket to discuss available ranks, durations, and payment.\n\n**🎥 MEDIA APPLICATION**\n\nWant to apply for Media? Open a ticket to apply.\n\n**🛡️ STAFF APPLICATION**\n\nWant to join Staff Team? Open a ticket to apply.')
      .setColor(0x2b2d31);

    const select = new StringSelectMenuBuilder()
      .setCustomId('ticket_select')
      .setPlaceholder('Select a category')
      .addOptions(
        new StringSelectMenuOptionBuilder().setLabel('PLAYER SUPPORT').setValue('player').setEmoji('🛠️'),
        new StringSelectMenuOptionBuilder().setLabel('RANK PURCHASE').setValue('rank').setEmoji('💎'),
        new StringSelectMenuOptionBuilder().setLabel('MEDIA APPLICATION').setValue('media').setEmoji('🎥'),
        new StringSelectMenuOptionBuilder().setLabel('STAFF APPLICATION').setValue('staff').setEmoji('🛡️'),
      );

    const row = new ActionRowBuilder().addComponents(select);
    await interaction.reply({ embeds: [embed], components: [row] });
  }

  if (interaction.isStringSelectMenu() && interaction.customId === 'ticket_select') {
    const type = interaction.values[0];
    const names = { player: 'PLAYER SUPPORT', rank: 'RANK PURCHASE', media: 'MEDIA APPLICATION', staff: 'STAFF APPLICATION' };
    const channelName = `ticket-${interaction.user.username}`.toLowerCase().replace(/[^a-z0-9-]/g, '');

    const existing = interaction.guild.channels.cache.find(c => c.name === channelName);
    if (existing) return interaction.reply({ content: `Tera ticket pehle se khula hai: ${existing}`, ephemeral: true });

    const channel = await interaction.guild.channels.create({
      name: channelName,
      type: ChannelType.GuildText,
      permissionOverwrites: [
        { id: interaction.guild.id, deny: [PermissionsBitField.Flags.ViewChannel] },
        { id: interaction.user.id, allow: [PermissionsBitField.Flags.ViewChannel, PermissionsBitField.Flags.SendMessages] },
        { id: client.user.id, allow: [PermissionsBitField.Flags.ViewChannel, PermissionsBitField.Flags.SendMessages] },
      ]
    });

    const closeBtn = new ButtonBuilder().setCustomId('close_ticket').setLabel('🔒 Close Ticket').setStyle(ButtonStyle.Danger);
    const row2 = new ActionRowBuilder().addComponents(closeBtn);

    const tEmbed = new EmbedBuilder()
      .setTitle(`🎫 ${names[type]} - Ticket`)
      .setDescription(`Hello ${interaction.user}, Staff jald hi aayega.\n\n**Category:** ${names[type]}\n**Apni problem yaha likho.**`)
      .setColor(0x00ff00);

    await channel.send({ content: `${interaction.user}`, embeds: [tEmbed], components: [row2] });
    await interaction.reply({ content: `Ticket ban gaya: ${channel}`, ephemeral: true });
  }

  if (interaction.isButton() && interaction.customId === 'close_ticket') {
    await interaction.reply({ content: 'Ticket 5 sec me band ho raha hai...' });
    setTimeout(() => interaction.channel.delete().catch(() => {}), 5000);
  }
});

client.login(process.env.TOKEN);
