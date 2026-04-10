import os
import requests
from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import CommandStart
from openai import OpenAI

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

client = OpenAI(api_key=OPENAI_API_KEY)


async def parse_invoice(image_path):
    with open(image_path, "rb") as f:
        img = f.read()

    response = client.responses.create(
        model="gpt-4.1",
        input=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": """
Витягни дані з накладної і поверни JSON:

{
  "number": "",
  "date": "",
  "supplier": "",
  "items": [
    {"name": "", "qty": 0, "price": 0, "total": 0}
  ],
  "total_sum": 0
}
"""
                    },
                    {
                        "type": "input_image",
                        "image": img
                    }
                ]
            }
        ]
    )

    return response.output_text


def send_to_1c(data):
    url = os.getenv("FAKE_1C_URL")  # ← тепер з env
    r = requests.post(url, json=data)
    return r.json()


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer("📸 Надішли фото накладної")


@dp.message(lambda msg: msg.photo)
async def handle_photo(message: Message):
    await message.answer("⏳ Обробляю...")

    file = await bot.get_file(message.photo[-1].file_id)
    downloaded = await bot.download_file(file.file_path)

    image_path = "/tmp/invoice.jpg"  # Render-safe
    with open(image_path, "wb") as f:
        f.write(downloaded.read())

    ai_result = await parse_invoice(image_path)

    import json
    try:
        data = json.loads(ai_result)
    except:
        await message.answer("❌ Помилка AI")
        return

    result = send_to_1c(data)

    await message.answer(f"✅ {result}")


if __name__ == "__main__":
    dp.run_polling(bot)
