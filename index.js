const { Client, GatewayIntentBits, EmbedBuilder, ActionRowBuilder, StringSelectMenuBuilder, StringSelectMenuOptionBuilder, ButtonBuilder, ButtonStyle, PermissionsBitField, ChannelType } = require('discord.js');
require('dotenv').config();
const fs = require('fs');

const client = new Client({ intents: [GatewayIntentBits.Guilds, GatewayIntentBits.GuildMessages, GatewayIntentBits.MessageContent, GatewayIntentBits.GuildMembers] });

// --- ROLE FILE ME SAVE HOGA, RESTART PE BHI NAHI BHOOLEGA ---
let supportRoles = {};
try { if (fs.existsSync('./roles.json')) supportRoles = JSON.parse(fs.readFileSync('./roles.json', 'utf8')); } catch(e) {}
function saveRoles() { fs.writeFileSync('./roles.json', JSON.stringify(supportRoles)); }
const claimedTickets = new Map();

const ticketCommands = [{ name: 'ticket', description: 'Ticket system', options: [
  { name: 'setup', description: 'Is channel me ticket panel lagao', type: 1 },
  { name: 'role', description: 'Kaunsa role ticket dekh payega? (Server banne ke baad ye chalana)', type: 1, options: [{ name: 'role', description: 'Staff role select karo', type: 8, required: true }] }
]}];

client.once('ready', async () => {
  console.log(`✅ Logged in as ${client.user.tag}`);
  for (const guild of client.guilds.cache.values()) { await guild.commands.set(ticketCommands); }
});
client.on('guildCreate', async guild => { await guild.commands.set(ticketCommands); });

client.on('interactionCreate', async interaction => {
  // --- 1. /ticket role CMD ---
  if (interaction.isChatInputCommand() && interaction.commandName === 'ticket' && interaction.options.getSubcommand() === 'role') {
    const role = interaction.options.getRole('role');
    supportRoles[interaction.guild.id] = role.id;
    saveRoles();
    return interaction.reply({ content: `✅ Done! Ab se sirf ${role} hi ticket dekh payega aur Claim kar payega.\nYe Role ab save ho gaya hai, restart pe bhi nahi bhoolega.`, ephemeral: true });
  }

  // --- 2. /ticket setup CMD ---
  if (interaction.isChatInputCommand() && interaction.commandName === 'ticket' && interaction.options.getSubcommand() === 'setup') {
    const savedRole = supportRoles[interaction.guild.id];
    const embed = new EmbedBuilder().setTitle('⚡ SERVER | SUPPORT CENTER')
      .setDescription(`**🛠️ PLAYER SUPPORT**\n\nHaving an issue or need help? Open a ticket and tell our team what's going on.\n\n**💎 RANK PURCHASE**\n\nWant to purchase a rank? Open a ticket to discuss available ranks, durations, and payment.\n\n**🎥 MEDIA APPLICATION**\n\nWant to apply for Media? Open a ticket to apply.\n\n**🛡️ STAFF APPLICATION**\n\nWant to join Staff Team? Open a ticket to apply.\n\n${savedRole ? `**Support Role:** <@&${savedRole}>` : `**Note:** Pehle \`/ticket role\` se staff role set karo!`}`)
      .setColor(0x2b2d31);
    const select = new StringSelectMenuBuilder().setCustomId('ticket_select').setPlaceholder('Select a category')
      .addOptions(
        new StringSelectMenuOptionBuilder().setLabel('PLAYER SUPPORT').setValue('player').setEmoji('🛠️'),
        new StringSelectMenuOptionBuilder().setLabel('RANK PURCHASE').setValue('rank').setEmoji('💎'),
        new StringSelectMenuOptionBuilder().setLabel('MEDIA APPLICATION').setValue('media').setEmoji('🎥'),
        new StringSelectMenuOptionBuilder().setLabel('STAFF APPLICATION').setValue('staff').setEmoji('🛡️'),
      );
    await interaction.reply({ embeds: [embed], components: [new ActionRowBuilder().addComponents(select)] });
  }

  // --- 3. TICKET BANANA (Baar-baar ban sakta hai) ---
  if (interaction.isStringSelectMenu() && interaction.customId === 'ticket_select') {
    const type = interaction.values[0];
    const names = { player: 'PLAYER SUPPORT', rank: 'RANK PURCHASE', media: 'MEDIA APPLICATION', staff: 'STAFF APPLICATION' };
    const random = Math.floor(1000 + Math.random() * 9000);
    const channelName = `ticket-${interaction.user.username.toLowerCase().replace(/[^a-z0-9-]/g, '')}-${random}`;
    const overwrites = [
      { id: interaction.guild.id, deny: [PermissionsBitField.Flags.ViewChannel] },
      { id: interaction.user.id, allow: [PermissionsBitField.Flags.ViewChannel, PermissionsBitField.Flags.SendMessages] },
      { id: client.user.id, allow: [PermissionsBitField.Flags.ViewChannel, PermissionsBitField.Flags.SendMessages] },
    ];
    const staffRoleId = supportRoles[interaction.guild.id];
    if (staffRoleId) overwrites.push({ id: staffRoleId, allow: [PermissionsBitField.Flags.ViewChannel, PermissionsBitField.Flags.SendMessages] });
    const channel = await interaction.guild.channels.create({ name: channelName, type: ChannelType.GuildText, permissionOverwrites: overwrites });
    const claimBtn = new ButtonBuilder().setCustomId('claim_ticket').setLabel('✋ Claim Ticket').setStyle(ButtonStyle.Success);
    const closeBtn = new ButtonBuilder().setCustomId('close_ticket').setLabel('🔒 Close Ticket').setStyle(ButtonStyle.Danger);
    const tEmbed = new EmbedBuilder().setTitle(`🎫 ${names[type]} - Ticket`).setDescription(`Hello ${interaction.user}, Staff jald hi aayega.\n\n**Category:** ${names[type]}\n**Status:** 🟡 Unclaimed`).setColor(0x00ff00);
    await channel.send({ content: `${interaction.user} ${staffRoleId ? `<@&${staffRoleId}>` : ''}`, embeds: [tEmbed], components: [new ActionRowBuilder().addComponents(claimBtn, closeBtn)] });
    await interaction.reply({ content: `Ticket ban gaya: ${channel}`, ephemeral: true });
  }

  // --- 4. CLAIM - Sirf Role wala ---
  if (interaction.isButton() && interaction.customId === 'claim_ticket') {
    const staffRoleId = supportRoles[interaction.guild.id];
    if (staffRoleId && !interaction.member.roles.cache.has(staffRoleId)) {
      return interaction.reply({ content: `❌ Sirf Staff hi Claim kar sakta hai!`, ephemeral: true });
    }
    if (claimedTickets.has(interaction.channel.id)) {
      return interaction.reply({ content: `❌ Ye ticket pehle se <@${claimedTickets.get(interaction.channel.id)}> ne claim kar liya hai!`, ephemeral: true });
    }
    claimedTickets.set(interaction.channel.id, interaction.user.id);
    const claimBtn = new ButtonBuilder().setCustomId('claim_ticket').setLabel(`✅ Claimed by ${interaction.user.username}`).setStyle(ButtonStyle.Success).setDisabled(true);
    const closeBtn = new ButtonBuilder().setCustomId('close_ticket').setLabel('🔒 Close Ticket').setStyle(ButtonStyle.Danger);
    await interaction.update({ components: [new ActionRowBuilder().addComponents(claimBtn, closeBtn)] });
    await interaction.channel.send(`🟢 **Ticket Claimed!** Ab is ticket ko ${interaction.user} handle karega.`);
  }

  // --- 5. CLOSE ---
  if (interaction.isButton() && interaction.customId === 'close_ticket') {
    const confirmBtn = new ButtonBuilder().setCustomId('confirm_close').setLabel('✅ Haa, Band Karo').setStyle(ButtonStyle.Danger);
    const cancelBtn = new ButtonBuilder().setCustomId('cancel_close').setLabel('❌ Ruko').setStyle(ButtonStyle.Secondary);
    return interaction.reply({ content: 'Pakka ticket band karna hai?', components: [new ActionRowBuilder().addComponents(confirmBtn, cancelBtn)], ephemeral: true });
  }
  if (interaction.isButton() && interaction.customId === 'confirm_close') {
    claimedTickets.delete(interaction.channel.id);
    await interaction.reply({ content: 'Ticket 5 sec me band ho raha hai...' });
    setTimeout(() => interaction.channel.delete().catch(() => {}), 5000);
  }
  if (interaction.isButton() && interaction.customId === 'cancel_close') {
    await interaction.update({ content: 'Ok, ticket khula rahega. ✅', components: [] });
  }
});
// ================= WELCOME - GHOSTMC =================
const WELCOME_CHANNEL_ID = "1561277119542067290";
const RULES_CHANNEL_ID = "1561277178031898654";
const GENERAL_CHANNEL_ID = "1561279186633621604";

client.on('guildMemberAdd', async member => {
  try {
    const channel = await member.guild.channels.fetch(WELCOME_CHANNEL_ID).catch(() => null);
    if (!channel) return;

    const embed = new EmbedBuilder()
      .setTitle('🔴 Welcome to GHOSTMC')
      .setDescription(`≪━━━◇◆◇━━━≫\n\n**Hello ${member}**\n**Welcome To The Server..!!**\n\n≪━━━◇◆◇━━━≫\n\n> **Read rules in <#${RULES_CHANNEL_ID}>**\n> **Join chat in <#${GENERAL_CHANNEL_ID}>**\n\n≪━━━◇◆◇━━━≫\n\n**❤️ User Info ❤️**\n> **Join Members ${member.guild.memberCount}**\n> **Username - ${member.user.username}**\n\n≪━━━◇◆◇━━━≫`)
      .setColor(0x2b2d31)
      .setThumbnail(member.user.displayAvatarURL({ dynamic: true, size: 256 }))
      .setFooter({ text: 'GHOSTMC' })
      .setTimestamp();

    await channel.send({ content: `${member}`, embeds: [embed] });
  } catch(e) { console.log('Welcome Error:', e.message); }
});
// ================= TEST WELCOME =================
client.on('messageCreate', async message => {
  if (message.content === '!testwelcome') {
    if (message.author.bot) return;

    const embed = new EmbedBuilder()
      .setTitle('🔴 Welcome to GHOSTMC')
      .setDescription(`≪━━━◇◆◇━━━≫\n\n**Hello ${message.author}**\n**Welcome To The Server..!!**\n\n≪━━━◇◆◇━━━≫\n\n> **Read rules in <#1561277178031898654>**\n> **Join chat in <#1561279186633621604>**\n\n≪━━━◇◆◇━━━≫\n\n**❤️ User Info ❤️**\n> **Join Members ${message.guild.memberCount}**\n> **Username - ${message.author.username}**\n\n≪━━━◇◆◇━━━≫`)
      .setColor(0x2b2d31)
      .setThumbnail(message.author.displayAvatarURL({ dynamic: true, size: 256 }))
      .setFooter({ text: 'GHOSTMC' })
      .setTimestamp();

    await message.channel.send({ content: `${message.author}`, embeds: [embed] });
  }
});
// ================= SAY + AUTORESPONDER =================
let autoresponders = {};
try { if (fs.existsSync('./autoresponders.json')) autoresponders = JSON.parse(fs.readFileSync('./autoresponders.json', 'utf8')); } catch(e) {}
function saveAuto() { fs.writeFileSync('./autoresponders.json', JSON.stringify(autoresponders)); }

// CMD register karna - Ticket + Say + Autoresponder sab
client.once('ready', async () => {
  const allCommands = [
    { name: 'ticket', description: 'Ticket system', options: [
      { name: 'setup', description: 'Is channel me ticket panel lagao', type: 1 },
      { name: 'role', description: 'Kaunsa role ticket dekh payega?', type: 1, options: [{ name: 'role', description: 'Staff role select karo', type: 8, required: true }] }
    ]},
    { name: 'say', description: 'Bot se kuch bhi bulwao', options: [{ name: 'message', description: 'Kya bulwana hai?', type: 3, required: true }] },
    { name: 'autoresponder', description: 'Auto reply set karo', options: [
      { name: 'add', description: 'Naya autoresponder banao', type: 1, options: [
        { name: 'trigger', description: 'Koi kya likhega? Ex: ip', type: 3, required: true },
        { name: 'reply', description: 'Bot kya jawab dega? Ex: play.xyz.xyz', type: 3, required: true }
      ]},
      { name: 'list', description: 'Saare autoresponder dekho', type: 1 },
      { name: 'remove', description: 'Koi autoresponder hatao', type: 1, options: [{ name: 'trigger', description: 'Kaunsa trigger hatana hai?', type: 3, required: true }] }
    ]}
  ];
  for (const guild of client.guilds.cache.values()) { await guild.commands.set(allCommands).catch(()=>{}); }
});

client.on('interactionCreate', async interaction => {
  if (!interaction.isChatInputCommand()) return;

  // --- /say ---
  if (interaction.commandName === 'say') {
    const msg = interaction.options.getString('message');
    await interaction.reply({ content: 'Bhej diya! ✅', ephemeral: true });
    await interaction.channel.send(msg);
  }

  // --- /autoresponder ---
  if (interaction.commandName === 'autoresponder') {
    const sub = interaction.options.getSubcommand();
    const gid = interaction.guild.id;
    if (!autoresponders[gid]) autoresponders[gid] = {};

    if (sub === 'add') {
      const trigger = interaction.options.getString('trigger').toLowerCase();
      const reply = interaction.options.getString('reply');
      autoresponders[gid][trigger] = reply;
      saveAuto();
      return interaction.reply({ content: `✅ Ho gaya!\n**Jab koi likhega:** \`${trigger}\`\n**Bot bolega:** \`${reply}\``, ephemeral: true });
    }
    if (sub === 'list') {
      const list = Object.entries(autoresponders[gid]);
      if (list.length === 0) return interaction.reply({ content: 'Abhi koi autoresponder nahi hai. `/autoresponder add` se banao.', ephemeral: true });
      const text = list.map(([t, r]) => `**${t}** -> ${r}`).join('\n');
      return interaction.reply({ content: `📋 **Autoresponders:**\n${text}`, ephemeral: true });
    }
    if (sub === 'remove') {
      const trigger = interaction.options.getString('trigger').toLowerCase();
      if (!autoresponders[gid][trigger]) return interaction.reply({ content: 'Ye trigger mila hi nahi!', ephemeral: true });
      delete autoresponders[gid][trigger];
      saveAuto();
      return interaction.reply({ content: `🗑️ \`${trigger}\` hata diya!`, ephemeral: true });
    }
  }
});

// --- Jab koi trigger likhega to bot reply karega ---
client.on('messageCreate', async message => {
  if (message.author.bot) return;
  if (message.content.startsWith('!testwelcome')) return;
  const gid = message.guild?.id;
  if (!gid || !autoresponders[gid]) return;
  const content = message.content.toLowerCase();
  for (const [trigger, reply] of Object.entries(autoresponders[gid])) {
    if (content.includes(trigger)) {
      await message.reply(reply);
      break;
    }
  }
});
client.login(process.env.TOKEN);
