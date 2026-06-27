# Discord Bot Configuration

## Discord Bot
To receive messages, a Discord bot needs to be created as a bot application in the Discord Developer Portal:
https://discord.com/developers/applications

The Discord bot supports two ways of sending messages:
1. **Webhook Mode**: Simple configuration, low permissions, suitable for scenarios where you only need to send messages.
2. **Bot API Mode**: High permissions, supports receiving commands, requires Bot Token and Channel ID configuration.

## Creating a Discord Bot

### 1. Log in to the Discord Developer Portal
Visit https://discord.com/developers/applications and log in using your Discord account.

### 2. Create an Application
Click the "New Application" button, enter the application name (e.g., A-share Intelligent Analysis Bot), and click "Create".

### 3. Configure the Bot
Click "Bot" in the left navigation bar, then click the "Add Bot" button and confirm the addition.

### 4. Get the Bot Token
On the Bot page, click the "Reset Token" button, then copy the generated Token (this is your `DISCORD_BOT_TOKEN`).

### 5. Configure Permissions
In the "Privileged Gateway Intents" section of the Bot page, enable the following options:
- Presence Intent
- Server Members Intent
- Message Content Intent

### 6. Add to Server
1. Click "OAuth2" > "URL Generator" in the left navigation bar.
2. In "Scopes", select:
   - `bot`
   - `applications.commands`
3. In "Bot Permissions", select:
   - Send Messages
   - Embed Links
   - Attach Files
   - Read Message History
   - Use Slash Commands
4. Copy the generated URL, open it in a browser, and select the server to which you want to add the bot.

### 7. Get Channel ID
1. In the Discord client, enable Developer Mode: Settings > Advanced > Developer Mode.
2. Right-click the channel where you want the bot to send messages, and select "Copy ID" (this is your `DISCORD_MAIN_CHANNEL_ID`).

## Configure Environment Variables

Add the following configuration to your `.env` file:

```env
# Discord Bot Configuration
DISCORD_BOT_TOKEN=your-discord-bot-token
DISCORD_MAIN_CHANNEL_ID=your-channel-id
DISCORD_WEBHOOK_URL=your-webhook-url (optional)
DISCORD_INTERACTIONS_PUBLIC_KEY=your-public-key (only required when receiving inbound Interaction/Webhook callbacks)
DISCORD_BOT_STATUS=A-share Intelligent Analysis | /help
```

If you configured Discord Interaction / Webhook inbound callbacks, make sure to copy the public key from `General Information -> Public Key` in the Discord Developer Portal and enter it in `DISCORD_INTERACTIONS_PUBLIC_KEY`; the system will use this public key to verify the Ed25519 signature of each inbound request, and will reject the request directly if signature verification fails.

## Webhook Mode Configuration (Optional)

If you only want to use Webhook mode to send messages and do not need a Bot Token, you can configure it using the following steps:

1. Right-click the channel and select "Edit Channel"
2. Click "Integrations" > "Webhooks" > "New Webhook"
3. Configure the Webhook name and avatar
4. Copy the Webhook URL (this is your `DISCORD_WEBHOOK_URL`)

## Supported Commands

The Discord bot supports the following Slash commands:

1. `/analyze <stock_code> [full_report]` - Analyze a specified stock code
   - `stock_code`: Stock code, such as 600519
   - `full_report`: Optional, whether to generate a full report (including market review)

2. `/market_review` - Get the market review report

3. `/help` - View help information

## Testing the Bot

1. Ensure the bot has been successfully added to your server
2. Type `/help` in the channel, and the bot will return help information
3. Type `/analyze 600519` to test the stock analysis function
4. Type `/market_review` to test the market review function

## Notes

1. Make sure your bot has sufficient permissions to send messages and use Slash commands in the channel
2. Regularly update your Bot Token to ensure security
3. Do not share your Bot Token with anyone
4. If the bot is not responding, check:
   - Whether the Bot Token is correct
   - Whether the Channel ID is correct
   - Whether the bot is online
   - Whether the bot has permissions to send messages

## Troubleshooting

- **Bot not responding to commands**: Check if the Bot Token and Channel ID are correct, and make sure the bot has been added to the server
- **Slash commands not showing**: Wait for a while (Discord needs to sync commands), or re-add the bot
- **Message sending failed**: Check channel permissions to make sure the bot has permissions to send messages

## Related Links

- [Discord Developer Portal](https://discord.com/developers/applications)
- [Discord Bot Documentation](https://discordpy.readthedocs.io/en/stable/)
- [Discord Slash Commands](https://discord.com/developers/docs/interactions/application-commands)
