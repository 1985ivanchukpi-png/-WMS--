import asyncio, httpx
from aiogram import Bot, Dispatcher, types, F
from aiogram.utils.keyboard import InlineKeyboardBuilder

TOKEN = "8723539313:AAHnIoTKiSNGgJ-pc8FpHsbhAaMpap7C71M"
API_URL = "http://api:8000"
CHANNEL_ID = "@pricecod"

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(F.text.regexp(r'^\d+$'))
async def find_item(message: types.Message):
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{API_URL}/product/{message.text}")
        if r.status_code == 200:
            p = r.json()
            kb = InlineKeyboardBuilder()
            kb.button(text="➕ 1", callback_data=f"upd_{p['barcode']}_1")
            kb.button(text="➖ 1", callback_data=f"upd_{p['barcode']}_-1")
            await message.answer(
                f"ID в базе: {p['id']}\n📦 <b>{p['name']}</b>\nОстаток: {p['stock_quantity']}",
                reply_markup=kb.as_markup(), parse_mode="HTML"
            )

@dp.callback_query(F.data.startswith("upd_"))
async def update_stock(call: types.CallbackQuery):
    _, barcode, amount = call.data.split("_")
    async with httpx.AsyncClient() as client:
        res = await client.post(f"{API_URL}/stock/update", json={"barcode": barcode, "quantity": int(amount)})
        if res.status_code == 200:
            data = res.json()
            # Лог в канал
            log = f"🔔 <b>Списание</b>\nID товара: {data['id']}\nОстаток: {data['new_quantity']}"
            try: await bot.send_message(CHANNEL_ID, log, parse_mode="HTML")
            except: pass
            await call.message.edit_text(f"✅ Обновлено! ID {data['id']} | Остаток: {data['new_quantity']}")

async def main(): await dp.start_polling(bot)
if __name__ == "__main__": asyncio.run(main())
