import os
import sys
import ctypes
import tkinter as tk
from tkinter import ttk
import database as db
import tema
from pdv import TelaPDV
from venda_telefones import TelaVendaTelefones
from clientes import TelaClientes
from produtos import TelaProdutos
from relatorios import TelaRelatorios

def caminho_recurso(arquivo):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, arquivo)

try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("sistemacaixa.pdv.local.1")
except Exception:
    pass

class AplicativoCaixa:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Caixa e Gestão de Estoque")
        self.root.geometry("960x630")

        try:
            caminho_ico = caminho_recurso("icone.ico")
            self.root.iconbitmap(default=caminho_ico)
        except Exception:
            pass

        db.inicializar_banco()
        tema.aplicar_tema(self.root, "escuro")

        # Barra superior
        barra_topo = ttk.Frame(self.root)
        barra_topo.pack(fill="x", padx=10, pady=(8, 0))

        ttk.Label(
            barra_topo, text="Controle de Caixa e Estoque", font=("Arial", 11, "bold")
        ).pack(side="left")

        self.btn_tema = ttk.Button(
            barra_topo, text="Alternar para Modo Claro", command=self.alternar_tema
        )
        self.btn_tema.pack(side="right")

        # Abas principais
        self.abas = ttk.Notebook(self.root)
        self.abas.pack(fill="both", expand=True, padx=10, pady=10)

        self.tela_pdv = TelaPDV(self.abas)
        self.tela_telefones = TelaVendaTelefones(self.abas)
        self.tela_clientes = TelaClientes(self.abas)
        self.tela_produtos = TelaProdutos(self.abas)
        self.tela_relatorios = TelaRelatorios(self.abas)

        self.abas.add(self.tela_pdv, text="Frente de Caixa (PDV)")
        self.abas.add(self.tela_telefones, text="Venda de Telefones")
        self.abas.add(self.tela_clientes, text="Clientes")
        self.abas.add(self.tela_produtos, text="Produtos e Margens")
        self.abas.add(self.tela_relatorios, text="Histórico e Lucro")

        self.abas.bind("<<NotebookTabChanged>>", self.ao_trocar_aba)

    def alternar_tema(self):
        novo_tema = "claro" if tema.tema_atual == "escuro" else "escuro"
        tema.aplicar_tema(self.root, novo_tema)

        texto_botao = "Alternar para Modo Escuro" if novo_tema == "claro" else "Alternar para Modo Claro"
        self.btn_tema.config(text=texto_botao)

        self.tela_pdv.atualizar_cores_tema()
        self.tela_telefones.atualizar_cores_tema()
        self.tela_clientes.atualizar_cores_tema()
        self.tela_produtos.atualizar_cores_tema()
        self.tela_relatorios.atualizar_cores_tema()

    def ao_trocar_aba(self, event):
        aba_atual = self.abas.nametowidget(self.abas.select())
        if hasattr(aba_atual, "atualizar_dados"):
            aba_atual.atualizar_dados()

if __name__ == "__main__":
    root = tk.Tk()
    app = AplicativoCaixa(root)
    root.mainloop()