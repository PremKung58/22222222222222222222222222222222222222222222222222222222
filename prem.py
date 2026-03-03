import discord
from discord.ext import commands
from discord.ui import Button, View, Modal, TextInput

from  myserver import server_on

import datetime

# --- 1. ตั้งค่าข้อมูลแก๊งของคุณ ---
TOKEN = 'MTM2MzAwNjk2OTI0NTYwMTkwMw.GtKAz9.woEz7AaKZ9kH-59P5BS0Yf49iefJemJaP9Q6Kc'
# ไอดีที่ได้รับอนุญาตให้ใช้คำสั่งได้
AUTHORIZED_IDS = [1402603404152279100, 394380894246404096]
LOG_CHANNEL_ID = 1478456098900934854 # ไอดีห้องที่ใบลาจะเด้งไปเตือน
# ลิงก์รูปภาพใหม่ที่คุณส่งมา
HEADER_IMAGE_URL = "https://media.discordapp.net/attachments/1478333566004756591/1478348018695798886/image.png?ex=69a81262&is=69a6c0e2&hm=f61e0d1f6cb146b054cfb894cdca554a592d2275583fe6abaa74a7db2f1ef360&=&format=webp&quality=lossless"

intents = discord.Intents.all()
bot = commands.Bot(command_prefix='!', intents=intents)

# --- 2. หน้าต่างกรอกใบลา (Modal) ---
class LeaveModal(Modal, title='📝 แบบฟอร์มแจ้งลาแก๊ง FiveM'):
    # เปลี่ยนหัวข้อเป็น "ชื่อคนลา" ตามที่คุณต้องการ
    leave_name = TextInput(label='ชื่อคนลา', placeholder='กรุณาใส่ชื่อของคุณในเกม', required=True)
    reason = TextInput(label='เหตุผลการลา', style=discord.TextStyle.paragraph, placeholder='ติดธุระ / ไปต่างจังหวัด', required=True)
    duration_days = TextInput(label='ลาทั้งหมดกี่วัน', placeholder='เช่น 3 วัน / 1 อาทิตย์', required=True)

    async def on_submit(self, interaction: discord.Interaction):
        # ดึงห้องจาก ID ที่คุณระบุ
        log_channel = bot.get_channel(LOG_CHANNEL_ID)
        
        if not log_channel:
            return await interaction.response.send_message(f"❌ ไม่พบห้องรับแจ้งลา (ID: {LOG_CHANNEL_ID})", ephemeral=True)

        # ตกแต่ง Embed ของใบลาให้สวยงามขึ้น
        embed = discord.Embed(
            title="📄 สมาชิกแจ้งลาพักแก๊ง FiveM", 
            description=f"**สวัสดีครับหัวหน้าแก๊ง มีสมาชิกมาแจ้งลาพักครับ!**",
            color=discord.Color.gold(), # สีเหลืองทองเพื่อความพรีเมียม
            timestamp=datetime.datetime.now()
        )
        embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)
        embed.add_field(name="👤 ชื่อคนลาในเกม", value=f"> {self.leave_name.value}", inline=True)
        embed.add_field(name="⏳ ลาทั้งหมดกี่วัน", value=f"> {self.duration_days.value}", inline=True)
        embed.add_field(name="💡 เหตุผลการลา", value=f"```fix\n{self.reason.value}\n```", inline=False)
        
        # เพิ่มรูปภาพใหม่ที่ด้านล่างของ Embed
        embed.set_image(url=HEADER_IMAGE_URL)
        embed.set_footer(text=f"User ID: {interaction.user.id}")

        # ส่งใบลาพร้อมแท็กชื่อคนแจ้งเพื่อให้เด้งเตือน
        await log_channel.send(content=f"🔔 มีสมาชิกมาแจ้งลาพักแก๊งครับ! {interaction.user.mention}", embed=embed)
        await interaction.response.send_message("✅ ส่งใบลาให้แอดมินเรียบร้อยแล้ว!", ephemeral=True)

# --- 3. ปุ่มกดแจ้งลา ---
class LeaveView(View):
    def __init__(self):
        super().__init__(timeout=None) # ปุ่มอยู่ถาวรแม้บอทจะรีสตาร์ท

    @discord.ui.button(label="📝 กดเพื่อแจ้งลา", style=discord.ButtonStyle.danger, custom_id="btn_leave_fivem_v5")
    async def leave_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(LeaveModal())

@bot.event
async def on_ready():
    bot.add_view(LeaveView())
    print(f'🚗 บอทแก๊ง {bot.user.name} ออนไลน์แล้ว! พร้อมระบบรูปภาพใหม่และการแจ้งเตือน')

# --- 4. คำสั่งติดตั้งปุ่ม ---
@bot.command()
async def setup_leave(ctx):
    # ตรวจสอบสิทธิ์ผู้สั่ง
    if ctx.author.id not in AUTHORIZED_IDS:
        return 

    # ข้อความตัวใหญ่ใช้ Markdown Header (#)
    embed = discord.Embed(
        title="📢 ระบบแจ้งลาพักแก๊ง FiveM",
        description="# กดปุ่มข้างล่างเพื่อแจ้งให้คนอื่นทราบ\n\nหากติดธุระไม่สามารถเข้าเซิร์ฟเวอร์ได้ กรุณากรอกรายละเอียดให้ชัดเจน",
        color=discord.Color.dark_red()
    )
    embed.set_image(url=HEADER_IMAGE_URL) # ใส่รูปภาพใหม่ใน Embed
    
    await ctx.send(embed=embed, view=LeaveView())
    try:
        await ctx.message.delete()
    except:
        pass

server_on()

bot.run(TOKEN)
