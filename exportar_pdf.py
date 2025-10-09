import customtkinter as ctk
import pandas as pd
from fpdf import FPDF
from fpdf.enums import XPos, YPos
import os
from datetime import datetime

# Novas importações para enviar e-mail
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import re # Adicionado para validação simples de e-mail

class JanelaEscolhaData(ctk.CTkToplevel):
    def __init__(self, master, arquivo_excel=None):
        super().__init__(master)
        self.title("Escolha a Data")
        self.iconbitmap("laranja.ico")
        self.geometry("450x450")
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

        # Novos widgets para envio de e-mail
        ctk.CTkLabel(self, text="E-mail do destinatário:", font=("Arial", 14)).pack(pady=(20, 5))
        self.entry_email = ctk.CTkEntry(self, placeholder_text="exemplo@email.com")
        self.entry_email.pack(pady=5)
        
        # Vincular a tecla 'Enter' ao campo de e-mail
        self.entry_email.bind("<Return>", self.ao_pressionar_enter)
        
        ctk.CTkButton(self, text="Exportar e Enviar PDF", command=self.exportar_e_enviar_pdf).pack(pady=10)

        self.status = ctk.CTkLabel(self, text="", text_color="gray")
        self.status.pack(pady=10)

    def exportar_dados_pdf(self):
        data_escolhida = self.entry_data.get().strip()
        arquivo_pdf = os.path.join("pdf", "exportado_filtrado.pdf")
        
        if not os.path.exists(self.arquivo_excel):
            self.status.configure(text=f"❌ Arquivo '{self.arquivo_excel}' não encontrado.", text_color="red")
            return False

        os.makedirs("pdf", exist_ok=True)
        
        try:
            excel_data = pd.read_excel(self.arquivo_excel, sheet_name=None)
            resultados = []

            for nome_aba, df in excel_data.items():
                if "Data" in df.columns:
                    df["Data"] = pd.to_datetime(df["Data"], errors="coerce", dayfirst=True)
                    df = df.dropna(subset=["Data"])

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
                return True
            else:
                self.status.configure(text="⚠️ Nenhum dado encontrado para o filtro.", text_color="orange")
                return False

        except Exception as e:
            self.status.configure(text=f"❌ Erro ao gerar PDF: {e}", text_color="red")
            return False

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

    def is_valid_email(self, email):
        """Validação básica de e-mail usando regex."""
        regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(regex, email)

    def enviar_email(self, destinatario, anexo_path):
        """Função para enviar um e-mail com anexo."""
        
        # ATENÇÃO: Substitua pelos seus dados e use uma senha de aplicativo
        remetente_email = "antonio0dev@gmail.com"
        remetente_senha = "cukg kdkl kpum pfur"
        
        try:
            msg = MIMEMultipart()
            msg['From'] = remetente_email
            msg['To'] = destinatario
            msg['Subject'] = "Relatório de Manutenção Cutrale"
            
            corpo = "Olá,\n\nSegue em anexo o relatório de manutenção filtrado conforme sua solicitação.\n\nAtenciosamente,\n\nEquipe de Manutenção"
            msg.attach(MIMEText(corpo, 'plain'))
            
            with open(anexo_path, 'rb') as anexo:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(anexo.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f"attachment; filename= {os.path.basename(anexo_path)}")
                msg.attach(part)
                
            servidor_smtp = "smtp.gmail.com"
            porta_smtp = 587
            
            server = smtplib.SMTP(servidor_smtp, porta_smtp)
            server.starttls()
            server.login(remetente_email, remetente_senha)
            text = msg.as_string()
            server.sendmail(remetente_email, destinatario, text)
            server.quit()
            
            return True, "E-mail enviado com sucesso!"
            
        except Exception as e:
            return False, f"Erro ao enviar e-mail: {e}"

    def exportar_e_enviar_pdf(self):
        destinatario = self.entry_email.get().strip()

        if not self.is_valid_email(destinatario):
            self.status.configure(text="⚠️ Por favor, insira um e-mail válido.", text_color="orange")
            return

        arquivo_pdf = os.path.join("pdf", "exportado_filtrado.pdf")
        
        pdf_gerado = self.exportar_dados_pdf()

        if pdf_gerado:
            sucesso, mensagem = self.enviar_email(destinatario, arquivo_pdf)
            if sucesso:
                self.status.configure(text="✅ PDF exportado e e-mail enviado!", text_color="green")
            else:
                self.status.configure(text=f"⚠️ PDF exportado, mas houve um erro no envio: {mensagem}", text_color="orange")

    def ao_pressionar_enter(self, event=None):
        """Método chamado quando a tecla 'Enter' é pressionada no campo de e-mail."""
        self.exportar_e_enviar_pdf()
        self.entry_email.delete(0, ctk.END)