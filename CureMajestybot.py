import discord
from discord.ext import commands
from discord import app_commands
import random
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

# ID
TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = 1229451440729100339
ROLE_ID = 1228925763105980456
EMOJI_ID = 1228980714414931988
MESSAGE_ID = 1229734190162116638

user_data = {}

async def sync_commands():
    print("コマンドを同期中…")
    await bot.tree.sync()
    print("同期が完了したよ！")

#起動時class定義
class MyBot(discord.Client):
    #コンストラクタ
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.reactions = True
        intents.messages = True
        intents.guilds = True
        super().__init__(intents=intents)
        self.guild_ids = {}
        self.guild_id = None
        print(f"起動準備中だよ！")

        self.tree = app_commands.CommandTree(self)

    #初回のみ
    async def setup_hook(self):
        print(f"実行準備中だよ！")
        asyncio.create_task(sync_commands())
        print(f"グローバルコマンド同期完了！")

    async def on_ready(self):
        print(f"ログインしました:{self.user}[{self.user.id}]")

        for guild in self.guilds:
            self.guild_ids[guild.id] = guild
            print(f"参加しているサーバー:{guild.name} (ID: {guild.id})")

    async def on_guild_join(self, guild):
        self.guild_id = guild.id
        print(f"新しいサーバーに参加したよ！: {self.guild_id}")
        await self.tree.sync(guild=discord.Object(id=self.guild_id))  # 新しいサーバーにコマンドを同期
        print(f"新しいサーバーでコマンド同期完了だよ！")

# クラスをインスタンス化
bot = MyBot()

# ポップアップ生成
@bot.tree.command(name="start", description="ポップを表示")
async def start_cmd(interaction: discord.Interaction):
    view = TagSelectionView(interaction.user)
    await interaction.response.send_message("タグを選択", view=view, ephemeral=True)

class TagSelectionView(discord.ui.View):
    def __init__(self, user):
        super().__init__()
        self.user = user

    @discord.ui.button(label="名前", style=discord.ButtonStyle.primary)
    async def select_name(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.user:
            return await interaction.response.send_message("NO", ephemeral=True)
        user_data[self.user.id] = "選択された名前"
        await interaction.response.send_message("完了したよ！メッセージは削除してね！", ephemeral=True)

    @discord.ui.button(label="数字", style=discord.ButtonStyle.success)
    async def select_number(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.user:
            return await interaction.response.send_message("NO", ephemeral=True)
        user_data[self.user.id] = str(random.randint(1, 100))
        await interaction.response.send_message("完了したよ！メッセージは削除してね！", ephemeral=True)

# ポップアップを表示
@bot.tree.command(name="show", description="内容公開")
async def show_cmd(interaction: discord.Interaction):
    user_id = interaction.user.id
    if user_id in user_data:
        content = user_data[user_id]
        await interaction.response.send_message(f"{interaction.user.mention}の選択: {content}")
    else:
        await interaction.response.send_message("選択されていない")

def get_server_info():
    if bot.guilds:
        return "\n".join([f"{guild.name}(ID:{guild.id})" for guild in bot.guilds])
    else:
        return "未取得だよ！"

#ステータス確認コマンド
@bot.tree.command(name="status", description="Botのステータスを表示")
@commands.is_owner()
async def status_cmd(interaction: discord.Interaction):
    embed = discord.Embed(title="Bot Status", color=discord.Color.green())
    embed.add_field(name="Server ID", value=get_server_info(), inline=False)
    embed.add_field(name="Channel ID", value=CHANNEL_ID, inline=False)
    embed.add_field(name="Role ID", value=ROLE_ID, inline=False)
    embed.add_field(name="Message ID", value=MESSAGE_ID, inline=False)
    embed.add_field(name="Emoji ID", value=EMOJI_ID, inline=False)
    
    await interaction.response.send_message(embed=embed, ephemeral=True)

bot.run(TOKEN)