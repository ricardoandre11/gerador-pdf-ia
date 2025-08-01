from flask import Blueprint, request, send_file
from app.services.llama import GroqClient
from fpdf import FPDF
import os
import re
from app import OUTPUT_DIR

pdf_bp = Blueprint('pdf', __name__)
groq = GroqClient()

class PDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            self.set_font('Arial', 'B', 16)
            self.set_text_color(0, 102, 204)
            self.cell(0, 10, self.titulo, ln=True, align='C')
            self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 10)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')

def limpar_linha(linha):
    return re.sub(r'[`#*]+', '', linha).strip()

def gerar_pdf(conteudo, nome_arquivo="output/aula.pdf", titulo="Aula Gerada"):
    pdf = PDF()
    pdf.titulo = titulo
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Arial", '', 12)
    pdf.set_text_color(0, 0, 0)

    linhas = conteudo.split('\n')
    in_codigo = False

    for linha in linhas:
        linha = linha.rstrip()

        if "```" in linha:
            in_codigo = not in_codigo
            if in_codigo:
                pdf.ln(2)
            continue

        if in_codigo:
            pdf.set_font("Courier", '', 11)
            pdf.set_fill_color(245, 245, 245)
            pdf.multi_cell(0, 6, linha, border=0, fill=True)
            pdf.set_font("Arial", '', 12)
        else:
            linha_limpa = limpar_linha(linha)

            if not linha_limpa:
                pdf.ln(4)
            elif linha_limpa.endswith(":") or linha_limpa == linha_limpa.upper():
                pdf.set_font("Arial", 'B', 12)
                pdf.multi_cell(0, 8, linha_limpa)
                pdf.set_font("Arial", '', 12)
            else:
                pdf.multi_cell(0, 8, linha_limpa)

    pdf.output(nome_arquivo)
    print(f"PDF estilizado salvo como: {nome_arquivo}")

@pdf_bp.route("/gerar-pdf", methods=["POST"])
def rota_gerar_pdf():
    dados = request.get_json()
    pergunta = dados.get("pergunta")
    nivel = dados.get("nivel")

    if not pergunta or not nivel:
        return {"erro": "Por favor, envie uma pergunta e o nivel no corpo do JSON."}, 400

    conteudo = ''.join(groq.generate_lesson(topic=pergunta, level=nivel))
    titulo = f"{pergunta.capitalize()} ({nivel.capitalize()})"
    nome_arquivo = os.path.join(OUTPUT_DIR, 'aula.pdf')
    gerar_pdf(conteudo, nome_arquivo, titulo=titulo)

    return send_file(nome_arquivo, as_attachment=True)
