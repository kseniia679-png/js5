


import logging
import os
from aiohttp import web
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command, CommandStart
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

# Токен берётся из переменных окружения на Render (BOT_TOKEN).
# Если запускаешь локально для проверки, можешь временно подставить токен от @BotFather.
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

# Render автоматически передаёт внешний HTTPS-адрес в RENDER_EXTERNAL_URL.
RENDER_EXTERNAL_URL = os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")
WEBHOOK_PATH = "/webhook"
WEBHOOK_URL = f"{RENDER_EXTERNAL_URL}{WEBHOOK_PATH}" if RENDER_EXTERNAL_URL else ""

# Порт, который Render выделяет для веб-сервиса.
PORT = int(os.getenv("PORT", "10000"))

if not BOT_TOKEN:
    raise ValueError(
        "Не задан BOT_TOKEN. Добавь его в Environment Variables на Render."
    )
    

bot = Bot("token=8993881869:AAHvrg7FVGNmvi_SlKnxTeIyeQa1Ikmfzow")

dp = Dispatcher()


@dp.message(CommandStart())
async def handle_start(message: types.Message) -> None:
    user_name = message.from_user.first_name if message.from_user else "друг"
    await message.answer(
        f"Привет, {user_name}! Я запущен автономно на Render и готов отвечать.\n\n"
        "Команды:\n"
        "/start — приветствие\n"
        "/help — справка\n"
        "/ping — проверка связи"
    )


@dp.message(Command("help"))
async def handle_help(message: types.Message) -> None:
    await message.answer(
        "Напиши мне любое текстовое сообщение, и я отвечу. "
        "Сервер работает в облаке, поэтому VS Code может быть закрыт."
    )


@dp.message(Command("ping"))
async def handle_ping(message: types.Message) -> None:
    await message.answer("Понг! Бот на связи.")


@dp.message(F.text)
async def handle_text(message: types.Message) -> None:
    await message.answer(f"Ты написал(а): {message.text}")


@dp.message()
async def handle_other(message: types.Message) -> None:
    await message.answer("Я получил сообщение, но пока умею отвечать только на текст и команды.")


async def on_startup(app: web.Application) -> None:
    if not WEBHOOK_URL:
        raise RuntimeError(
            "Не найден RENDER_EXTERNAL_URL. Убедись, что бот запущен как Web Service на Render."
        )
    await bot.set_webhook(url=WEBHOOK_URL, drop_pending_updates=True)
    logging.info("Webhook успешно установлен: %s", WEBHOOK_URL)


async def on_shutdown(app: web.Application) -> None:
    logging.info("Остановка бота и удаление webhook...")
    await bot.delete_webhook()
    await bot.session.close()


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    app = web.Application()
    app.on_startup.append(on_startup)
    app.on_shutdown.append(on_shutdown)

    # Привязываем обработчик Telegram Webhook к пути /webhook
    SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path=WEBHOOK_PATH)
    setup_application(app, dp, bot=bot)

    web.run_app(app, host="0.0.0.0", port=PORT)


if __name__ == "__main__":
    main()
