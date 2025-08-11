import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm

root = os.path.dirname(os.path.dirname(__file__))
tpl_dir = os.path.join(root, "templates")
os.makedirs(tpl_dir, exist_ok=True)
path = os.path.join(tpl_dir, "receta_base.pdf")

c = canvas.Canvas(path, pagesize=A4)
c.setFont("Helvetica-Bold", 20); c.drawString(30*mm, 280*mm, "RECETA MÉDICA")
c.setFont("Helvetica", 11)
c.drawString(30*mm, 250*mm, "Nombre: ________________________________")
c.drawString(30*mm, 240*mm, "RUT: ___________________________________")
c.drawString(30*mm, 220*mm, "Medicamento: ____________________________")
c.drawString(30*mm, 210*mm, "Indicación: _____________________________")
c.setFont("Helvetica-Oblique", 9); c.drawString(30*mm, 25*mm, "Firma y Timbre")
c.showPage(); c.save()
print("Plantilla de ejemplo creada en:", path)
