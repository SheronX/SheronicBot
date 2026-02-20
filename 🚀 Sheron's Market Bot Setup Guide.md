# 🚀 Sheron's Market Bot Setup Guide

Follow these steps to get your bot online and running on **Render**.

## 1. Discord Developer Portal Setup
1. Go to [Discord Developer Portal](https://discord.com/developers/applications).
2. Create a **New Application** and name it (e.g., "Sheron's Market").
3. Go to the **Bot** tab:
   - Click **Reset Token** and copy your token.
   - Scroll down to **Privileged Gateway Intents** and turn ON:
     - `Presence Intent`
     - `Server Members Intent`
     - `Message Content Intent`
4. Go to **OAuth2** -> **URL Generator**:
   - Select `bot` and `applications.commands`.
   - Select `Administrator` permissions.
   - Copy the URL and paste it into your browser to invite the bot to your server.

## 2. Get Your IDs
To fill out the `config.json`, you need specific IDs from Discord:
1. Enable **Developer Mode** in Discord (User Settings -> Advanced -> Developer Mode).
2. Right-click your **Staff/Owner Role** -> `Copy Role ID`.
3. Right-click your `#vouches` channel -> `Copy Channel ID`.
4. Right-click your `#stock` channel -> `Copy Channel ID`.

## 3. Configure the Bot
Open the `config.json` file and replace the placeholders with your actual data:
- `token`: Your bot token.
- `ltc_address`: Your Litecoin wallet address.
- `staff_role_id`: The ID of your staff/owner role.
- `vouch_channel_id`: The ID of your vouch channel.
- `stock_channel_id`: The ID of your stock channel.

## 4. Hosting on Render (24/7 Free)
1. Create a free account on [Render.com](https://render.com).
2. Create a **New Web Service** (or **Background Worker** if available).
3. Connect your GitHub repository (upload these files to a private GitHub repo first).
4. Render will automatically detect the `requirements.txt` and `Procfile`.
5. **Important:** Make sure the `config.json` is included in your repo or set the values as Environment Variables if you modify the code to use them.

## 5. Bot Commands
- `!setup`: Run this in the channel where you want the "Open Ticket" message to appear.
- `/setrate [rate]`: Change the Robux rate (e.g., 4.2).
- `/setstock [amount]`: Update the stock display.
- `/vouch @seller [amount] [comment]`: For customers to leave a vouch.
- `/close`: Use this inside a ticket to close it and prompt the user for a vouch.

---
**Note:** If you need to add more features later, just let me know!
