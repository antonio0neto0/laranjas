import customtkinter as ctk 
from planilha_manager import PlanilhaManager
from registro_manutencao import JanelaRegistroManutencao
import os

class AppCriacao(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.iconbitmap("laranja.ico") 
        self.title("Gerenciador de Planilhas")
        self.geometry("400x300")
        self.resizable(False, False)
        self.master = master  # Referência para a janela inicial

        # Sobrescreve o X para fechar tudo
        self.protocol("WM_DELETE_WINDOW", self.fechar_tudo)

        # Adiciona à lista de janelas filhas da main, se existir
        if hasattr(master, "janelas_filhas"):
            master.janelas_filhas.append(self)

        self.planilha = PlanilhaManager()
        self.create_widgets()

    def create_widgets(self):
        ctk.CTkLabel(self, text="Gerenciador de Planilhas Excel", font=("Arial", 18, "bold")).pack(pady=10)

        ctk.CTkButton(self, text="Criar Planilha", command=self.criar_planilha).pack(pady=10)

        self.entry_aba = ctk.CTkEntry(self, placeholder_text="Nome da nova aba")
        self.entry_aba.pack(pady=10)

        ctk.CTkButton(self, text="Criar Aba", command=self.criar_aba).pack(pady=10)

        # Frame para os botões "Abrir Registro" e "Voltar"
        frame_botoes = ctk.CTkFrame(self)
        frame_botoes.pack(pady=15)

        ctk.CTkButton(frame_botoes, text="Abrir Registro de Manutenção",
                      command=self.abrir_janela_manutencao, width=180).pack(side="left", padx=5)
        ctk.CTkButton(frame_botoes, text="Voltar", command=self.voltar, width=100).pack(side="left", padx=5)

        self.label_status = ctk.CTkLabel(self, text="", text_color="gray")
        self.label_status.pack(pady=10)

    def criar_planilha(self):
        resultado = self.planilha.criar_planilha()
        self.label_status.configure(text=resultado)

    def criar_aba(self):
        nome_aba = self.entry_aba.get().strip()
        if not nome_aba:
            self.label_status.configure(text="❌ Digite o nome da aba.")
            return
        resultado = self.planilha.criar_aba(nome_aba.title())
        self.label_status.configure(text=resultado)
        self.entry_aba.delete(0, 'end')

    def abrir_janela_manutencao(self):
        if not os.path.exists(self.planilha.arquivo):
            self.label_status.configure(text="❌ Crie a planilha primeiro.")
            return
        self.withdraw()
        JanelaRegistroManutencao(self, self.planilha.arquivo).grab_set()

    def voltar(self):
        self.destroy()  # Fecha a janela de criação
        if self.master:
            self.master.deiconify()  # Volta para a janela inicial

    def fechar_tudo(self):
        """Fecha tudo quando clica no X"""
        if self.master:
            if hasattr(self.master, "fechar_tudo"):
                self.master.fechar_tudo()
