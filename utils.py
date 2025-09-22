# utils.py
def set_icon(window, caminho_icone="laranja.ico"):
    """
    Define o ícone de uma janela Tkinter / CustomTkinter.
    """
    try:
        window.iconbitmap(caminho_icone)
    except Exception as e:
        print(f"Não foi possível definir o ícone: {e}")
