from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

input_file = "sample_resume.txt"
output_file = "sample_resume.pdf"

pdf = canvas.Canvas(output_file, pagesize=A4)

width, height = A4
y = height - 50

pdf.setFont("Helvetica", 11)

with open(input_file, "r", encoding="utf-8") as file:
    for line in file:
        line = line.strip()

        if y < 50:
            pdf.showPage()
            pdf.setFont("Helvetica", 11)
            y = height - 50

        pdf.drawString(50, y, line[:100])
        y -= 20

pdf.save()

print("TXT successfully converted to PDF!")