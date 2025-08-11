import os, re, uuid, pytz
from datetime import datetime
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, ContextTypes, filters
from pdf_utils import render_prescription_pdf, FieldData

load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
FILES_DIR = os.path.join(os.getcwd(), "files")
os.makedirs(FILES_DIR, exist_ok=True)

def normalize_key(k: str) -> str:
    return (k.strip().lower()
            .replace("í","i").replace("ó","o").replace("á","a")
            .replace("é","e").replace("ú","u"))

def parse_message(message: str) -> dict:
    data = {}
    parts = [p for p in re.split(r"[;\n]+", message) if p.strip()]
    for part in parts:
        if ":" in part:
            k, v = part.split(":", 1)
            data[normalize_key(k)] = v.strip()
    if "indicacion" not in data and "indicaciones" in data:
        data["indicacion"] = data["indicaciones"]
    return data

def clean_rut(rut: str) -> str:
    return re.sub(r"[^0-9kK]", "", rut)

def validate_rut(rut: str) -> bool:
    s = clean_rut(rut)
    if len(s) < 2:
        return False
    body, dv = s[:-1], s[-1].lower()
    try:
        digits = list(map(int, body))
    except ValueError:
        return False
    factors = [2,3,4,5,6,7]
    acc = 0; f = 0
    for d in reversed(digits):
        acc += d * factors[f]
        f = (f + 1) % len(factors)
    mod = 11 - (acc % 11)
    dv_calc = "0" if mod == 11 else "k" if mod == 10 else str(mod)
    return dv == dv_calc

def format_rut(rut: str) -> str:
    s = clean_rut(rut)
    body, dv = s[:-1], s[-1].upper()
    body_rev = body[::-1]
    chunks = [body_rev[i:i+3] for i in range(0, len(body_rev), 3)]
    body_fmt = ".".join(ch[::-1] for ch in chunks[::-1])
    return f"{body_fmt}-{dv}"

def today_santiago() -> str:
    tz = pytz.timezone("America/Santiago")
    d = datetime.now(tz)
    months = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"]
    return f"{d.day} de {months[d.month-1]} de {d.year}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Envíame: Nombre, RUT, Medicamento e Indicación.\n"
        "Ejemplo:\n"
        "Nombre: Juan Pérez; RUT: 12.345.678-5; Medicamento: Amoxicilina 500 mg; Indicación: 1 c/8h x 7 días"
    )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (update.message.text or "").strip()
    data = parse_message(text)
    missing = [f for f in ["nombre","rut","medicamento","indicacion"] if f not in data or not data[f]]
    if missing:
        await update.message.reply_text(
            "Faltan campos: " + ", ".join(missing) +
            "\nEjemplo:\nNombre: Juan Pérez; RUT: 12.345.678-5; Medicamento: Amoxicilina 500 mg; Indicación: 1 c/8h x 7 días"
        )
        return

    if not validate_rut(data["rut"]):
        await update.message.reply_text("RUT no válido. Verifica el dígito verificador (formato 12.345.678-5).")
        return

    fname = f"receta_{uuid.uuid4().hex}.pdf"
    out_path = os.path.join(FILES_DIR, fname)

    field_data = FieldData(
        nombre=data["nombre"],
        rut=format_rut(data["rut"]),
        medicamento=data["medicamento"],
        indicacion=data["indicacion"],
        fecha=today_santiago()
    )

    try:
        render_prescription_pdf(field_data, out_path)
    except Exception as e:
        await update.message.reply_text("Error al generar el PDF. Intenta de nuevo.")
        return

    await update.message.reply_document(document=open(out_path, "rb"), filename="receta.pdf")

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.run_polling()

if __name__ == "__main__":
    main()
