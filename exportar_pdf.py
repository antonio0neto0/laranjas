import customtkinter as ctk
import pandas as pd
from fpdf import FPDF
from fpdf.enums import XPos, YPos
import os
from datetime import datetime

class JanelaEscolhaData(ctk.CTkToplevel):
    def __init__(self, master, arquivo_excel=None):
        super().__init__(master)
        self.title("Escolha a Data")
        self.iconbitmap("laranja.ico")
        self.geometry("350x350")
        self.resizable(False, False)
        self.arquivo_excel = arquivo_excel or f"Manutenção Cutrale {datetime.now().year}.xlsx"
        self.create_widgets()

    def create_widgets(self):
        ctk.CTkLabel(self, text="Escolha a data (DD/MM/AAAA)", font=("Arial", 14)).pack(pady=10)

        self.entry_data = ctk.CTkEntry(self, placeholder_text=datetime.now().strftime("%d/%m/%Y"))
        self.entry_data.pack(pady=5)

        instrucoes = (
            "Exemplos de uso:\n"
            "• 15/05/2025 → apenas esse dia\n"
            "• 05/2025 → todos os registros de Maio/2025\n"
            "• 2025 → todas as manutenções do ano\n"
            "• 15 → todos os dias 15 de qualquer mês/ano\n"
            "• Vazio → todas as datas"
        )
        ctk.CTkLabel(self, text=instrucoes, justify="left", font=("Arial", 12), text_color="gray").pack(pady=10)

        ctk.CTkButton(self, text="Exportar para PDF", command=self.exportar_dados_pdf).pack(pady=10)

        self.status = ctk.CTkLabel(self, text="", text_color="gray")
        self.status.pack(pady=10)

    def exportar_dados_pdf(self):
        data_escolhida = self.entry_data.get().strip()

        if not os.path.exists(self.arquivo_excel):
            self.status.configure(text=f"❌ Arquivo '{self.arquivo_excel}' não encontrado.", text_color="red")
            return

        # Garante que a pasta "pdf" exista
        os.makedirs("pdf", exist_ok=True)
        arquivo_pdf = os.path.join("pdf", "exportado_filtrado.pdf")

        try:
            excel_data = pd.read_excel(self.arquivo_excel, sheet_name=None)
            resultados = []

            for nome_aba, df in excel_data.items():
                if "Data" in df.columns:
                    # Converte para datetime e remove hora
                    df["Data"] = pd.to_datetime(df["Data"], errors="coerce", dayfirst=True)
                    df = df.dropna(subset=["Data"])

                    # Filtra conforme entrada do usuário
                    if data_escolhida:
                        filtro = data_escolhida
                        if "/" in filtro:
                            partes = filtro.split("/")
                            if len(partes) == 2:  # Mês/Ano
                                mes = int(partes[0])
                                ano = int(partes[1])
                                df_filtrado = df[(df["Data"].dt.month == mes) & (df["Data"].dt.year == ano)]
                            elif len(partes) == 3:  # Dia/Mês/Ano
                                dia = int(partes[0])
                                mes = int(partes[1])
                                ano = int(partes[2])
                                df_filtrado = df[(df["Data"].dt.day == dia) &
                                                 (df["Data"].dt.month == mes) &
                                                 (df["Data"].dt.year == ano)]
                        else:
                            if len(filtro) == 4:  # Ano
                                ano = int(filtro)
                                df_filtrado = df[df["Data"].dt.year == ano]
                            else:  # Apenas dia
                                dia = int(filtro)
                                df_filtrado = df[df["Data"].dt.day == dia]
                    else:
                        df_filtrado = df

                    if not df_filtrado.empty:
                        df_filtrado = df_filtrado.copy()
                        df_filtrado["Aba"] = nome_aba
                        df_filtrado["Data"] = df_filtrado["Data"].dt.strftime("%d/%m/%Y")
                        resultados.append(df_filtrado)

            if resultados:
                resultado_final = pd.concat(resultados, ignore_index=True)
                self.gerar_pdf(resultado_final, arquivo_pdf)
                self.status.configure(text=f"✅ PDF salvo em '{arquivo_pdf}'", text_color="green")
                os.startfile(arquivo_pdf)
            else:
                self.status.configure(text="⚠️ Nenhum dado encontrado para o filtro.", text_color="orange")

        except Exception as e:
            self.status.configure(text=f"❌ Erro ao gerar PDF: {e}", text_color="red")

    def gerar_pdf(self, df, arquivo_pdf):
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        col_width = pdf.epw / len(df.columns)
        row_height = 8

        def adicionar_cabecalho():
            pdf.set_font("helvetica", "B", 14)
            pdf.cell(0, 10, "Relatório de Manutenções", border=0, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.ln(5)
            pdf.set_font("helvetica", "B", 10)
            for col_name in df.columns:
                pdf.cell(col_width, row_height, str(col_name), border=1, align="C")
            pdf.ln(row_height)

        # ✅ Adiciona a primeira página antes de escrever qualquer célula
        pdf.add_page()
        adicionar_cabecalho()
        pdf.set_font("helvetica", "", 9)

        for _, row in df.iterrows():
            if pdf.get_y() > 250:
                pdf.add_page()
                adicionar_cabecalho()
            for item in row:
                pdf.cell(col_width, row_height, str(item)[:20], border=1)
            pdf.ln(row_height)

        pdf.output(arquivo_pdf)
