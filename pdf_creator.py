from fpdf import FPDF
import tempfile

def create_pdf(history):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    for idx, (q, a) in enumerate(history, 1):
        pdf.multi_cell(0, 10, f"Q{idx}: {q}\nA{idx}: {a}\n")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmpfile:
        pdf.output(tmpfile.name)
        return tmpfile.name
