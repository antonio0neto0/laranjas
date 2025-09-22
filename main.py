import customtkinter as ctk
import os
from janela_criacao import AppCriacao
import pandas as pd
from fpdf import FPDF
from fpdf.enums import XPos, YPos

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.col_width = None
        self.row_height = 8
        self.page_width = None

    def header_table(self, columns):
        """Cabeçalhos da tabela"""
        self.set_font("helvetica", "B", 10)
        for col_name in columns:
            self.cell(self.col_width, self.row_height, str(col_name), border=1, align="C")
        self.ln(self.row_height)

class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Laranjas - Sistema de Manutenção")
        self.geometry("400x300")
        self.resizable(False, False)
        self.iconbitmap("laranja.ico")

        self.janelas_filhas = []

        self.protocol("WM_DELETE_WINDOW", self.fechar_tudo)
        self.create_widgets()

    def create_widgets(self):
        ctk.CTkLabel(self, text="Bem-vindo Funcionário", font=("Arial", 18, "bold")).pack(pady=20)
        ctk.CTkLabel(self, text="Faça seus registros ou gere o PDF", font=("Arial", 14, "bold")).pack(pady=10)

        frame_botoes = ctk.CTkFrame(self)
        frame_botoes.pack(pady=10)

        ctk.CTkButton(frame_botoes, text="Manutenções", command=self.abrir_criacao, width=180).pack(side="left", padx=5)
        self.botao_pdf = ctk.CTkButton(frame_botoes, text="Abrir PDF Completo", command=self.abrir_pdf, width=180)
        self.botao_pdf.pack(side="left", padx=5)

        self.label_status = ctk.CTkLabel(self, text="", text_color="red")
        self.label_status.pack(pady=10)

    def abrir_criacao(self):
        self.withdraw()
        app_criacao = AppCriacao(master=self)
        self.janelas_filhas.append(app_criacao)
        app_criacao.grab_set()

    def abrir_pdf(self):
        arquivo_excel = "Manutenção Cutrale 2025.xlsx"
        pasta_pdf = "pdf"
        os.makedirs(pasta_pdf, exist_ok=True)
        arquivo_pdf = os.path.join(pasta_pdf, "Todas Manutenções.pdf")

        if not os.path.exists(arquivo_excel):
            self.label_status.configure(text="❌ Crie um registro primeiro.")
            return

        try:
            excel_data = pd.read_excel(arquivo_excel, sheet_name=None)
            todos_dados = []

            for nome_aba, df in excel_data.items():
                df = df.copy()
                if "Data" in df.columns:
                    df["Data"] = pd.to_datetime(df["Data"], errors="coerce", dayfirst=True).dt.strftime("%d/%m/%Y")
                df["Aba"] = nome_aba
                todos_dados.append(df)

            df_final = pd.concat(todos_dados, ignore_index=True)

            # Criação do PDF
            pdf = PDF()
            pdf.add_page()
            pdf.set_auto_page_break(auto=True, margin=15)
            pdf.set_font("helvetica", "B", 14)
            pdf.cell(0, 10, "Todas as Manutenções", border=0, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.ln(5)

            pdf.page_width = pdf.epw
            pdf.col_width = pdf.page_width / len(df_final.columns)

            # Cabeçalho da tabela
            pdf.header_table(df_final.columns)

            pdf.set_font("helvetica", "", 9)

            for _, row in df_final.iterrows():
                if pdf.get_y() + pdf.row_height > pdf.h - pdf.b_margin:
                    pdf.add_page()
                    pdf.header_table(df_final.columns)

                for item in row:
                    pdf.cell(pdf.col_width, pdf.row_height, str(item)[:20], border=1)
                pdf.ln(pdf.row_height)

            pdf.output(arquivo_pdf)
            os.startfile(arquivo_pdf)

            self.botao_pdf.configure(state="disabled")
            self.after(5000, lambda: self.botao_pdf.configure(state="normal"))
            self.label_status.configure(text="")

        except Exception as e:
            self.label_status.configure(text=f"❌ Falha ao gerar PDF: {e}")

    def fechar_tudo(self):
        for janela in self.janelas_filhas:
            if janela.winfo_exists():
                janela.destroy()
        self.destroy()


if __name__ == "__main__":
    app = MainApp()
    app.mainloop()
