import os
from dataclasses import dataclass
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from PyPDF2 import PdfReader, PdfWriter
from dotenv import load_dotenv

load_dotenv()
TEMPLATE_PDF = os.getenv("TEMPLATE_PDF", "templates/receta_base.pdf")

FIELD_POS = {
    "fecha": (140*mm, 270*mm),
    "nombre": (30*mm, 245*mm),
    "rut": (30*mm, 235*mm),
    "medicamento": (30*mm, 215*mm),
    "indicacion": (30*mm, 205*mm),
}

@dataclass
class FieldData:
    nombre: str
    rut: str
    medicamento: str
    indicacion: str
    fecha: str

def _wrap_text(s: str, width: int):
    lines = []
    cur = ""
    for ch in s:
        cur += ch
        if len(cur) >= width and ch == " ":
            lines.append(cur.strip())
            cur = ""
    if cur.strip():
        lines.append(cur.strip())
    return lines

def _make_overlay(tmp_pdf_path: str, data: FieldData):
    c = canvas.Canvas(tmp_pdf_path, pagesize=A4)
    c.setFont("Helvetica", 12)
    x,y = FIELD_POS["fecha"];        c.drawString(x, y, f"Santiago, {data.fecha}")
    x,y = FIELD_POS["nombre"];       c.drawString(x, y, f"Paciente: {data.nombre}")
    x,y = FIELD_POS["rut"];          c.drawString(x, y, f"RUT: {data.rut}")
    x,y = FIELD_POS["medicamento"];  c.drawString(x, y, f"Medicamento: {data.medicamento}")
    x,y = FIELD_POS["indicacion"]
    text_obj = c.beginText(x, y); text_obj.setFont("Helvetica", 12)
    for line in _wrap_text(data.indicacion, 90):
        text_obj.textLine(line)
    c.drawText(text_obj)
    c.showPage(); c.save()

def render_prescription_pdf(data: FieldData, output_path: str):
    tmp_overlay = output_path + ".overlay.pdf"
    _make_overlay(tmp_overlay, data)

    with open(TEMPLATE_PDF, "rb") as f_tpl, open(tmp_overlay, "rb") as f_ovl:
        reader_tpl = PdfReader(f_tpl)
        reader_ovl = PdfReader(f_ovl)
        writer = PdfWriter()
        base_page = reader_tpl.pages[0]
        overlay_page = reader_ovl.pages[0]
        base_page.merge_page(overlay_page)
        writer.add_page(base_page)
        for i in range(1, len(reader_tpl.pages)):
            writer.add_page(reader_tpl.pages[i])
        with open(output_path, "wb") as f_out:
            writer.write(f_out)
    try: os.remove(tmp_overlay)
    except Exception: pass
