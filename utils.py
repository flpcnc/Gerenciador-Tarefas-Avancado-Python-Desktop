# utils.py
# Parte 1/1

from tkinter import messagebox

def mostrar_erro(titulo: str, mensagem: str) -> None:
    """
    Exibe uma caixa de diálogo de erro padronizada.

    Args:
        titulo (str): O título da janela de erro.
        mensagem (str): A mensagem a ser exibida.
    """
    messagebox.showerror(titulo, mensagem)

def mostrar_info(titulo: str, mensagem: str) -> None:
    """
    Exibe uma caixa de diálogo de informação padronizada.

    Args:
        titulo (str): O título da janela de informação.
        mensagem (str): A mensagem a ser exibida.
    """
    messagebox.showinfo(titulo, mensagem)

def validar_entrada(texto: str) -> bool:
    """
    Valida se um texto de entrada não está vazio ou apenas com espaços.

    Args:
        texto (str): O texto a ser validado.

    Returns:
        bool: True se o texto for válido, False caso contrário.
    """
    return bool(texto and not texto.isspace())