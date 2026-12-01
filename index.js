const { Client, GatewayIntentBits, ActivityType } = require('discord.js');
require('dotenv').config();

const client = new Client({
  intents: [
    GatewayIntentBits.Guilds,
    GatewayIntentBits.GuildMessages,
    GatewayIntentBits.MessageContent,
    GatewayIntentBits.GuildMembers
  ]
});

client.once('ready', () => {
  console.log(`✅ Logged in as ${client.user.tag}`);
  client.user.setActivity('GHOST MC | !help', { type: ActivityType.Watching });
});

client.on('messageCreate', async (message) => {
  if (message.author.bot) return;

  if (message.content === '!ping') {
    message.reply(`🏓 Pong! Ping: ${client.ws.ping}ms`);
  }

  if (message.content === '!help') {
    message.reply(`**👻 GHOST BOT Commands:**\n\`!ping\` - Bot ka ping dekhne ke liye\n\`!hello\` - Hello bolne ke liye\n\`!server\` - Server ki info`);
  }

  if (message.content === '!hello') {
    message.reply(`Hello ${message.author} ! Welcome to GHOST 👻`);
  }

  if (message.content === '!server') {
    message.reply(`**Server:** ${message.guild.name}\n**Members:** ${message.guild.memberCount}`);
  }
});

client.login(process.env.TOKEN);
