from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from datetime import datetime
import os

class PlanilhaManager:
    def __init__(self, nome_da_planilha='Manutenção Cutrale', ano_atual=None):
        self.ano_atual = ano_atual if ano_atual else datetime.now().year
        self.nome_da_planilha = nome_da_planilha
        self.arquivo = f"{self.nome_da_planilha} {self.ano_atual}.xlsx"
        self.workbook = None

    def criar_planilha(self):
        if os.path.exists(self.arquivo):
            return f"⚠️ Arquivo '{self.arquivo}' já existe."
        else:
            self.workbook = Workbook()
            self.workbook.save(self.arquivo)
            return f"✅ Arquivo '{self.arquivo}' criado."

    def criar_aba(self, nome_da_aba):
        if not os.path.exists(self.arquivo):
            return "❌ Arquivo não encontrado. Crie a planilha primeiro."
        self.workbook = load_workbook(self.arquivo)

        if nome_da_aba in self.workbook.sheetnames:
            return f"⚠️ A aba '{nome_da_aba}' já existe."

        self.workbook.create_sheet(nome_da_aba)
        sheet = self.workbook[nome_da_aba]
        cabecalhos = ['Equipamento', 'Area', 'Observação', 'Data', 'Horario', 'Turno', 'Ação']

        for col, valor in enumerate(cabecalhos, start=1):
            cell = sheet.cell(row=1, column=col)
            cell.value = valor
            cell.font = Font(bold=True)

        if 'Sheet' in self.workbook.sheetnames:
            del self.workbook['Sheet']

        try:
            self.workbook.save(self.arquivo)
            return f"✅ Aba '{nome_da_aba}' criada no arquivo '{self.arquivo}'."
        except PermissionError:
            return f"❌ Feche o arquivo '{self.arquivo}' antes de salvar."
