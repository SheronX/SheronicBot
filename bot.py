import discord
from discord.ext import commands
from discord import app_commands
import json
import os
import asyncio

# Load configuration
def load_config():
    with open('config.json', 'r') as f:
        return json.load(f)

config = load_config()

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="💰 Buy Robux", style=discord.ButtonStyle.green, custom_id="buy_robux")
    async def buy_robux(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "robux")

    @discord.ui.button(label="🎭 Limiteds Trading", style=discord.ButtonStyle.blurple, custom_id="limiteds_trading")
    async def limiteds_trading(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "limiteds")

    async def create_ticket(self, interaction: discord.Interaction, ticket_type):
        guild = interaction.guild
        category = discord.utils.get(guild.categories, name="Tickets")
        if not category:
            category = await guild.create_category("Tickets")

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.get_role(int(config['staff_role_id'])): discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }

        channel = await guild.create_text_channel(
            name=f"{ticket_type}-{interaction.user.name}",
            category=category,
            overwrites=overwrites
        )

        await interaction.response.send_message(f"Ticket created: {channel.mention}", ephemeral=True)

        if ticket_type == "robux":
            embed = discord.Embed(title="💰 Buy Robux", description=f"Welcome {interaction.user.mention}! Please enter the amount of Robux you want to buy (Minimum: {config['min_robux']}).", color=discord.Color.green())
            await channel.send(embed=embed)

            def check(m):
                return m.author == interaction.user and m.channel == channel and m.content.isdigit()

            try:
                msg = await bot.wait_for('message', check=check, timeout=300)
                amount = int(msg.content)
                if amount < config['min_robux']:
                    await channel.send(f"❌ Minimum amount is {config['min_robux']}. Please open a new ticket or wait for staff.")
                else:
                    price = (amount / 1000) * config['rate']
                    calc_embed = discord.Embed(title="Price Calculation", color=discord.Color.gold())
                    calc_embed.add_field(name="Amount", value=f"{amount:,} Robux", inline=True)
                    calc_embed.add_field(name="Rate", value=f"${config['rate']} per 1k", inline=True)
                    calc_embed.add_field(name="Total Price", value=f"${price:.2f} (LTC)", inline=False)
                    calc_embed.add_field(name="LTC Address", value=f"`{config['ltc_address']}`", inline=False)
                    
                    view = discord.ui.View()
                    view.add_item(discord.ui.Button(label="I've Paid", style=discord.ButtonStyle.success, custom_id="paid_button"))
                    
                    await channel.send(embed=calc_embed, view=view)
            except asyncio.TimeoutError:
                await channel.send("Timed out. Please type the amount when you are ready.")

        elif ticket_type == "limiteds":
            embed = discord.Embed(title="🎭 Limiteds Trading", description=f"Welcome {interaction.user.mention}! Please provide your Roblox profile link and the items you are offering/looking for.", color=discord.Color.blurple())
            await channel.send(embed=embed)

class MarketBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        self.add_view(TicketView())
        await self.tree.sync()

bot = MarketBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')

@bot.command()
@commands.has_permissions(administrator=True)
async def setup(ctx):
    embed = discord.Embed(title="Sheron's Market", description="Click a button below to open a ticket!", color=discord.Color.blue())
    await ctx.send(embed=embed, view=TicketView())

@bot.tree.command(name="setrate", description="Set the Robux rate (e.g., 4.5)")
@app_commands.describe(rate="The new rate per 1k Robux")
async def setrate(interaction: discord.Interaction, rate: float):
    if not any(role.id == int(config['staff_role_id']) for role in interaction.user.roles) and not interaction.user.guild_permissions.administrator:
        return await interaction.response.send_message("❌ You don't have permission to use this command.", ephemeral=True)
    
    config['rate'] = rate
    with open('config.json', 'w') as f:
        json.dump(config, f, indent=4)
    
    await interaction.response.send_message(f"✅ Rate updated to **${rate}** per 1k Robux.")

@bot.tree.command(name="setstock", description="Update the current Robux stock")
@app_commands.describe(amount="The new stock amount")
async def setstock(interaction: discord.Interaction, amount: int):
    if not any(role.id == int(config['staff_role_id']) for role in interaction.user.roles) and not interaction.user.guild_permissions.administrator:
        return await interaction.response.send_message("❌ You don't have permission to use this command.", ephemeral=True)
    
    config['stock'] = amount
    with open('config.json', 'w') as f:
        json.dump(config, f, indent=4)
    
    stock_channel = bot.get_channel(int(config['stock_channel_id']))
    if stock_channel:
        embed = discord.Embed(title="📦 Current Stock", description=f"**{amount:,} Robux** available!", color=discord.Color.blue())
        await stock_channel.send(embed=embed)
    
    await interaction.response.send_message(f"✅ Stock updated to **{amount:,} Robux**.")

@bot.tree.command(name="vouch", description="Leave a vouch for a seller")
@app_commands.describe(seller="The person you bought from", amount="Amount of Robux/Items", comment="Your feedback")
async def vouch(interaction: discord.Interaction, seller: discord.Member, amount: str, comment: str):
    vouch_channel = bot.get_channel(int(config['vouch_channel_id']))
    if not vouch_channel:
        return await interaction.response.send_message("❌ Vouch channel not configured.", ephemeral=True)
    
    embed = discord.Embed(title="✅ New Vouch!", color=discord.Color.green())
    embed.add_field(name="Seller", value=seller.mention, inline=True)
    embed.add_field(name="Buyer", value=interaction.user.mention, inline=True)
    embed.add_field(name="Amount", value=amount, inline=False)
    embed.add_field(name="Comment", value=comment, inline=False)
    embed.set_footer(text="Verified Transaction")
    
    await vouch_channel.send(embed=embed)
    await interaction.response.send_message(f"✅ Thank you for your vouch! It has been posted in {vouch_channel.mention}.")

@bot.tree.command(name="close", description="Close the current ticket")
async def close(interaction: discord.Interaction):
    if "robux-" in interaction.channel.name or "limiteds-" in interaction.channel.name:
        await interaction.response.send_message("Closing ticket in 5 seconds...")
        
        # Mention user and prompt for vouch
        user_name = interaction.channel.name.split('-')[1]
        user = discord.utils.get(interaction.guild.members, name=user_name)
        
        if user:
            vouch_channel = bot.get_channel(int(config['vouch_channel_id']))
            await interaction.channel.send(f"✅ Transaction complete! {user.mention}, please leave a vouch in {vouch_channel.mention if vouch_channel else '#vouches'} using `/vouch`!")
        
        await asyncio.sleep(5)
        await interaction.channel.delete()
    else:
        await interaction.response.send_message("❌ This command can only be used in ticket channels.", ephemeral=True)

if __name__ == "__main__":
    bot.run(config['token'])
