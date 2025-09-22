import customtkinter as ctk
from openpyxl import load_workbook
from datetime import datetime
from exportar_pdf import JanelaEscolhaData

class JanelaRegistroManutencao(ctk.CTkToplevel):
    def __init__(self, master, arquivo_excel):
        super().__init__(master)
        self.title("Registro de Manutenções")
        self.iconbitmap("laranja.ico")
        self.geometry("600x450")
        self.resizable(False, False)

        self.master = master
        self.arquivo = arquivo_excel
        self.workbook = load_workbook(self.arquivo)
        self.abas = self.workbook.sheetnames
        self.sheet = None

        # Fecha tudo ao clicar no X
        self.protocol("WM_DELETE_WINDOW", self.fechar_tudo)

        # Adiciona à lista de janelas filhas da main, se existir
        if hasattr(master, "janelas_filhas"):
            master.janelas_filhas.append(self)

        self.create_widgets()

    def create_widgets(self):
        agora = datetime.now()
        ctk.CTkLabel(self, text="Registro de Manutenção", font=("Arial", 18, "bold")).pack(pady=10)

        self.selected_aba = ctk.StringVar(value=self.abas[0])
        ctk.CTkLabel(self, text="Selecione a aba:").pack()
        ctk.CTkOptionMenu(self, values=self.abas, variable=self.selected_aba).pack(pady=5)

        frame_campos = ctk.CTkFrame(self)
        frame_campos.pack(padx=20, pady=10, fill='x')

        self.entries = {}
        campos = {
            "Equipamento": "",
            "Area": "",
            "Observacao": "",
            "Data": agora.strftime("%d/%m/%Y"),
            "Horario": agora.strftime("%H:%M"),
            "Turno": "Manhã/Tarde/Noite"
        }

        for i, (campo, valor) in enumerate(campos.items()):
            linha = i // 2
            coluna = (i % 2) * 2
            ctk.CTkLabel(frame_campos, text=campo + ":").grid(row=linha, column=coluna, sticky='w', padx=5, pady=5)
            entry = ctk.CTkEntry(frame_campos)
            if campo in ["Data", "Horario"]:
                entry.insert(0, valor)
            entry.grid(row=linha, column=coluna + 1, sticky='ew', padx=5, pady=5)
            self.entries[campo.lower()] = entry

        # 🔹 Foco inicial no campo Equipamento
        self.entries["equipamento"].focus()

        linha_acao = len(campos)//2
        ctk.CTkLabel(frame_campos, text="Ação:").grid(row=linha_acao, column=0, sticky='w')
        self.acao_var = ctk.StringVar(value="AP")
        ctk.CTkRadioButton(frame_campos, text="AP", variable=self.acao_var, value="AP").grid(row=linha_acao, column=1, sticky='w')
        ctk.CTkRadioButton(frame_campos, text="AC", variable=self.acao_var, value="AC").grid(row=linha_acao, column=2, sticky='w')

        frame_campos.grid_columnconfigure(1, weight=1)
        frame_campos.grid_columnconfigure(3, weight=1)

        ctk.CTkButton(self, text="Registrar Manutenção", command=self.registrar_manutencao).pack(pady=15)
        self.status_label = ctk.CTkLabel(self, text="", text_color="gray")
        self.status_label.pack()

        frame_botoes = ctk.CTkFrame(self)
        frame_botoes.pack(pady=10)
        ctk.CTkButton(frame_botoes, text="Exportar PDF", command=self.abrir_exportar, width=140).pack(side="left", padx=10)
        ctk.CTkButton(frame_botoes, text="Voltar", command=self.fechar_janela, width=140).pack(side="left", padx=10)

    def registrar_manutencao(self):
        try:
            self.sheet = self.workbook[self.selected_aba.get()]

            # Pega os valores de Data e Horário
            data_str = self.entries["data"].get()
            horario_str = self.entries["horario"].get()

            # Valida Data
            try:
                datetime.strptime(data_str, "%d/%m/%Y")
            except ValueError:
                self.status_label.configure(text="❌ Data inválida. Use DD/MM/AAAA.", text_color="red")
                return

            # Valida Horário
            try:
                datetime.strptime(horario_str, "%H:%M")
            except ValueError:
                self.status_label.configure(text="❌ Horário inválido. Use HH:MM.", text_color="red")
                return

            # Cria lista do registro
            registro = [self.entries[campo].get().upper() for campo in ["equipamento","area","observacao"]]
            registro += [data_str, horario_str, self.entries["turno"].get().upper(), self.acao_var.get()]

            if not all(registro):
                self.status_label.configure(text="❌ Preencha todos os campos.")
                return

            self.sheet.append(registro)
            self.workbook.save(self.arquivo)
            self.status_label.configure(text="✅ Manutenção registrada!", text_color="green")

            # Limpa campos, exceto Data e Horário (atualiza para atual)
            for campo, entry in self.entries.items():
                entry.delete(0, 'end')
            self.entries["data"].insert(0, datetime.now().strftime("%d/%m/%Y"))
            self.entries["horario"].insert(0, datetime.now().strftime("%H:%M"))
            self.entries["equipamento"].focus()  # 🔹 Reforça foco de volta no Equipamento

        except Exception as e:
            self.status_label.configure(text=f"Erro: {e}", text_color="red")

    def abrir_exportar(self):
        JanelaEscolhaData(self, self.arquivo).grab_set()

    def fechar_janela(self):
        self.destroy()
        if self.master:
            self.master.deiconify()

    def fechar_tudo(self):
        """Fecha tudo quando clica no X"""
        if self.master:
            if hasattr(self.master, "fechar_tudo"):
                self.master.fechar_tudo()
