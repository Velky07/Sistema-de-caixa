import tkinter as tk
from tkinter import ttk

TEMAS = {
    "escuro": {
        "bg": "#1e1e1e",
        "bg_secundario": "#252526",
        "bg_input": "#333333",
        "fg": "#f0f0f0",
        "fg_suave": "#b0b0b0",
        "borda": "#3e3e42",
        "destaque": "#0e639c",
        "destaque_hover": "#1177bb",
        "selecao": "#264f78",
        "verde": "#4ade80",
        "azul": "#60a5fa",
        "vermelho": "#f87171",
    },
    "claro": {
        "bg": "#f3f3f3",
        "bg_secundario": "#ffffff",
        "bg_input": "#ffffff",
        "fg": "#1e1e1e",
        "fg_suave": "#555555",
        "borda": "#cccccc",
        "destaque": "#0078d4",
        "destaque_hover": "#106ebe",
        "selecao": "#cce8ff",
        "verde": "#1b7a2b",
        "azul": "#0055aa",
        "vermelho": "#b30000",
    },
}

tema_atual = "escuro"

def obter_cores():
    return TEMAS[tema_atual]

def aplicar_tema(root, nome_tema=None):
    global tema_atual
    if nome_tema in TEMAS:
        tema_atual = nome_tema

    c = TEMAS[tema_atual]
    style = ttk.Style(root)
    style.theme_use("clam")

    root.configure(bg=c["bg"])

    # Estilo da lista interna dos Comboboxes
    root.option_add("*TCombobox*Listbox.background", c["bg_input"])
    root.option_add("*TCombobox*Listbox.foreground", c["fg"])
    root.option_add("*TCombobox*Listbox.selectBackground", c["selecao"])
    root.option_add("*TCombobox*Listbox.selectForeground", c["fg"])

    # Frames e Labels
    style.configure("TFrame", background=c["bg"])
    style.configure("TLabel", background=c["bg"], foreground=c["fg"])
    style.configure("TLabelframe", background=c["bg"], bordercolor=c["borda"])
    style.configure("TLabelframe.Label", background=c["bg"], foreground=c["fg"], font=("Arial", 9, "bold"))

    # Botões
    style.configure(
        "TButton",
        background=c["bg_input"],
        foreground=c["fg"],
        bordercolor=c["borda"],
        padding=(10, 5),
    )
    style.map(
        "TButton",
        background=[("active", c["destaque"]), ("pressed", c["destaque_hover"])],
        foreground=[("active", "#ffffff")],
    )

    # Entradas e Combobox
    style.configure(
        "TEntry",
        fieldbackground=c["bg_input"],
        foreground=c["fg"],
        insertcolor=c["fg"],
        bordercolor=c["borda"],
    )
    style.map(
        "TEntry",
        fieldbackground=[("disabled", c["bg"])],
        foreground=[("disabled", c["fg_suave"])],
    )

    style.configure(
        "TCombobox",
        fieldbackground=c["bg_input"],
        background=c["bg_input"],
        foreground=c["fg"],
        arrowcolor=c["fg"],
        bordercolor=c["borda"],
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", c["bg_input"])],
        foreground=[("readonly", c["fg"])],
    )

    # Abas (Notebook)
    style.configure("TNotebook", background=c["bg"], bordercolor=c["borda"])
    style.configure(
        "TNotebook.Tab",
        background=c["bg_secundario"],
        foreground=c["fg_suave"],
        padding=(14, 6),
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", c["destaque"])],
        foreground=[("selected", "#ffffff")],
    )

    # Tabelas (Treeview)
    style.configure(
        "Treeview",
        background=c["bg_secundario"],
        fieldbackground=c["bg_secundario"],
        foreground=c["fg"],
        bordercolor=c["borda"],
        rowheight=26,
    )
    style.configure(
        "Treeview.Heading",
        background=c["bg_input"],
        foreground=c["fg"],
        bordercolor=c["borda"],
        font=("Arial", 9, "bold"),
    )
    style.map(
        "Treeview",
        background=[("selected", c["selecao"])],
        foreground=[("selected", "#ffffff" if tema_atual == "escuro" else c["fg"])],
    )