# temas.py
# Parte 1/1
# Módulo para gerenciamento de temas (claro e escuro).

from typing import Dict, Any

# Dicionário com as cores e fontes para o tema claro
TEMA_CLARO: Dict[str, Dict[str, Any]] = {
    "app": {"bg": "#ECECEC"},
    "frame": {"bg": "#ECECEC"},
    "label": {"bg": "#ECECEC", "fg": "#212121", "font": ("Segoe UI", 11)},
    "button": {"bg": "#BDBDBD", "fg": "#212121", "relief": "flat", "font": ("Segoe UI", 10, "bold")},
    "button_colorido": {"fg": "#FFFFFF", "relief": "flat", "font": ("Segoe UI", 10, "bold")},
    "entry": {"bg": "#FFFFFF", "fg": "#212121", "relief": "solid", "bd": 1, "insertbackground": "#000000"},
    "listbox": {"bg": "#FFFFFF", "fg": "#212121", "selectbackground": "#3498db", "selectforeground": "#FFFFFF"},
    "listbox_concluida": {"fg": "#757575"},
    "filtro": {"bg": "#E0E0E0", "fg": "#212121", "relief": "flat"}
}

# Dicionário com as cores e fontes para o tema escuro
TEMA_ESCURO: Dict[str, Dict[str, Any]] = {
    "app": {"bg": "#212121"},
    "frame": {"bg": "#212121"},
    "label": {"bg": "#212121", "fg": "#F5F5F5", "font": ("Segoe UI", 11)},
    "button": {"bg": "#424242", "fg": "#F5F5F5", "relief": "flat", "font": ("Segoe UI", 10, "bold")},
    "button_colorido": {"fg": "#FFFFFF", "relief": "flat", "font": ("Segoe UI", 10, "bold")},
    "entry": {"bg": "#424242", "fg": "#F5F5F5", "relief": "solid", "bd": 1, "insertbackground": "#FFFFFF"},
    "listbox": {"bg": "#303030", "fg": "#F5F5F5", "selectbackground": "#54a8e8", "selectforeground": "#FFFFFF"},
    "listbox_concluida": {"fg": "#9E9E9E"},
    "filtro": {"bg": "#424242", "fg": "#F5F5F5", "relief": "flat"}
}


def aplicar_tema(widget, tema: Dict[str, Dict[str, Any]]):
    """
    Aplica recursivamente um tema a um widget e a todos os seus filhos.

    Args:
        widget: O widget raiz (ou qualquer widget) ao qual o tema será aplicado.
        tema: O dicionário do tema (TEMA_CLARO ou TEMA_ESCURO).
    """
    import tkinter as tk
    from tkinter import ttk

    # Mapeia o nome da classe do widget para a chave do dicionário de tema
    widget_class_name = widget.winfo_class()

    # Aplica o tema ao widget atual
    if widget_class_name in ('Tk', 'Toplevel'):
        widget.configure(bg=tema["app"]["bg"])
    elif widget_class_name in ('TFrame', 'Frame', 'Labelframe'):
        widget.configure(bg=tema["frame"]["bg"])
    elif widget_class_name in ('TLabel', 'Label'):
        widget.configure(**tema["label"])
    elif widget_class_name in ('TButton', 'Button'):
        # Botões coloridos (Adicionar, etc.) são tratados na interface
        # para manter suas cores específicas. Este é para botões genéricos.
        if 'fg' not in widget.cget('fg'):  # Heurística para não sobrescrever botões coloridos
            widget.configure(**tema["button"])
    elif widget_class_name in ('TEntry', 'Entry'):
        widget.configure(**tema["entry"])
    elif widget_class_name == 'Listbox':
        widget.configure(**tema["listbox"])
    elif isinstance(widget, ttk.Combobox):
        style = ttk.Style()
        style.map('TCombobox', fieldbackground=[('readonly', tema["entry"]["bg"])])
        style.map('TCombobox', selectbackground=[('readonly', tema["entry"]["bg"])])
        style.map('TCombobox', selectforeground=[('readonly', tema["entry"]["fg"])])
        style.map('TCombobox', foreground=[('readonly', tema["entry"]["fg"])])
        style.map('TCombobox', background=[('readonly', tema["entry"]["bg"])])

    # Aplica o tema recursivamente aos filhos
    for child in widget.winfo_children():
        aplicar_tema(child, tema)