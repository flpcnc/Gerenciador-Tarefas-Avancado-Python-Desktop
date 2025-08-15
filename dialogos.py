# dialogos.py
# Parte 1/1
# Versão 2.3 - Passa dados extras para o gerenciador para um histórico completo.

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Dict, Any
from datetime import datetime

try:
    from tkcalendar import DateEntry

    CALENDARIO_DISPONIVEL = True
except ImportError:
    CALENDARIO_DISPONIVEL = False

from tarefas import Tarefa, GerenciadorTarefas


class DialogoTarefa(tk.Toplevel):
    def __init__(self, parent, titulo: str, gerenciador: GerenciadorTarefas, tarefa: Optional[Tarefa] = None,
                 categorias: list = []):
        super().__init__(parent)
        self.transient(parent)
        self.title(titulo)

        self.parent = parent
        self.gerenciador = gerenciador
        self.tarefa = tarefa
        self.categorias_disponiveis = ["Trabalho", "Pessoal", "Estudo"] + categorias
        self.resultado: Optional[Dict[str, Any]] = None

        self.notebook = ttk.Notebook(self)
        self.frame_principal = ttk.Frame(self.notebook)
        self.frame_sub_tarefas = ttk.Frame(self.notebook)

        self.notebook.add(self.frame_principal, text='Detalhes da Tarefa')
        if self.tarefa:
            self.notebook.add(self.frame_sub_tarefas, text='Sub-tarefas (Checklist)')

        self.notebook.pack(expand=True, fill="both", padx=10, pady=10)

        self._criar_widgets_principais()
        if self.tarefa:
            self._criar_widgets_sub_tarefas()
            self._atualizar_lista_sub_tarefas()

        self.buttonbox()
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self._cancelar)

        self.geometry(f"+{parent.winfo_rootx() + 50}+{parent.winfo_rooty() + 50}")
        self.wait_window(self)

    def _criar_widgets_principais(self):
        body = self.frame_principal
        tk.Label(body, text="Descrição:").grid(row=0, column=0, sticky="w", pady=5, padx=5)
        self.entry_descricao = tk.Entry(body, width=50)
        self.entry_descricao.grid(row=0, column=1, columnspan=2, sticky="ew", padx=5)
        if self.tarefa: self.entry_descricao.insert(0, self.tarefa.descricao)
        tk.Label(body, text="Vencimento:").grid(row=1, column=0, sticky="w", pady=5, padx=5)
        if CALENDARIO_DISPONIVEL:
            self.entry_data = DateEntry(body, width=12, date_pattern='dd/mm/yyyy', locale='pt_BR')
        else:
            self.entry_data = tk.Entry(body);
            self.entry_data.insert(0, "dd/mm/aaaa")
        self.entry_data.grid(row=1, column=1, sticky="w", padx=5)
        if self.tarefa and self.tarefa.data_vencimento:
            data = datetime.fromisoformat(self.tarefa.data_vencimento)
            if CALENDARIO_DISPONIVEL:
                self.entry_data.set_date(data)
            else:
                self.entry_data.delete(0, tk.END); self.entry_data.insert(0, data.strftime("%d/%m/%Y"))
        tk.Label(body, text="Prioridade:").grid(row=2, column=0, sticky="w", pady=5, padx=5)
        self.combo_prioridade = ttk.Combobox(body, values=["1: Baixa", "2: Média", "3: Alta"], state="readonly")
        self.combo_prioridade.grid(row=2, column=1, sticky="w", padx=5)
        self.combo_prioridade.set(
            f"{self.tarefa.prioridade}: {['Baixa', 'Média', 'Alta'][self.tarefa.prioridade - 1]}" if self.tarefa else "1: Baixa")
        tk.Label(body, text="Categoria:").grid(row=3, column=0, sticky="w", pady=5, padx=5)
        self.combo_categoria = ttk.Combobox(body, values=list(set(self.categorias_disponiveis)))
        self.combo_categoria.grid(row=3, column=1, sticky="w", padx=5)
        if self.tarefa and self.tarefa.categoria: self.combo_categoria.set(self.tarefa.categoria)

    def _criar_widgets_sub_tarefas(self):
        body = self.frame_sub_tarefas
        body.columnconfigure(0, weight=1);
        body.rowconfigure(1, weight=1)
        frame_entrada = ttk.Frame(body)
        frame_entrada.grid(row=0, column=0, sticky="ew", pady=5);
        frame_entrada.columnconfigure(0, weight=1)
        self.entry_sub_tarefa = ttk.Entry(frame_entrada, width=40)
        self.entry_sub_tarefa.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.entry_sub_tarefa.bind("<Return>", lambda e: self._adicionar_sub_tarefa())
        btn_adicionar = ttk.Button(frame_entrada, text="Adicionar Sub-tarefa", command=self._adicionar_sub_tarefa)
        btn_adicionar.grid(row=0, column=1)
        self.lista_sub_tarefas = tk.Listbox(body, selectmode=tk.SINGLE, font=("Segoe UI Symbol", 10))
        self.lista_sub_tarefas.grid(row=1, column=0, sticky="nsew")
        self.lista_sub_tarefas.bind("<Double-1>", lambda e: self._alternar_status_sub_tarefa())
        frame_acoes = ttk.Frame(body)
        frame_acoes.grid(row=2, column=0, sticky="ew", pady=5)
        btn_concluir = ttk.Button(frame_acoes, text="Concluir/Pendente", command=self._alternar_status_sub_tarefa)
        btn_concluir.pack(side=tk.LEFT)
        btn_remover = ttk.Button(frame_acoes, text="Remover", command=self._remover_sub_tarefa)
        btn_remover.pack(side=tk.RIGHT)

    def _atualizar_lista_sub_tarefas(self):
        self.lista_sub_tarefas.delete(0, tk.END)
        self.tarefa.sub_tarefas = self.gerenciador.listar_sub_tarefas_por_tarefa(self.tarefa.id)
        for sub in self.tarefa.sub_tarefas:
            status = "✔" if sub.concluida else "☐"
            self.lista_sub_tarefas.insert(tk.END, f"{status} {sub.descricao}")
            if sub.concluida: self.lista_sub_tarefas.itemconfig(tk.END, {'fg': 'gray'})

    def _adicionar_sub_tarefa(self):
        descricao = self.entry_sub_tarefa.get().strip()
        if not descricao: return
        self.gerenciador.adicionar_sub_tarefa(self.tarefa.id, descricao)
        self.entry_sub_tarefa.delete(0, tk.END)
        self._atualizar_lista_sub_tarefas()

    def _remover_sub_tarefa(self):
        selecionado = self.lista_sub_tarefas.curselection()
        if not selecionado: return
        sub_tarefa = self.tarefa.sub_tarefas[selecionado[0]]
        if messagebox.askyesno("Confirmar", f"Deseja remover a sub-tarefa '{sub_tarefa.descricao}'?"):
            self.gerenciador.remover_sub_tarefa(self.tarefa.id, sub_tarefa.id, sub_tarefa.descricao)
            self._atualizar_lista_sub_tarefas()

    def _alternar_status_sub_tarefa(self):
        selecionado = self.lista_sub_tarefas.curselection()
        if not selecionado: return

        sub_tarefa = self.tarefa.sub_tarefas[selecionado[0]]
        novo_status = not sub_tarefa.concluida

        # CORREÇÃO: Passa os dados necessários para o método atualizado do gerenciador.
        self.gerenciador.atualizar_sub_tarefa(
            id_tarefa_pai=self.tarefa.id,
            id_sub_tarefa=sub_tarefa.id,
            descricao_sub=sub_tarefa.descricao,
            dados={"concluida": int(novo_status)}
        )
        self._atualizar_lista_sub_tarefas()

    def buttonbox(self):
        box = ttk.Frame(self)
        ttk.Button(box, text="Salvar e Fechar", command=self._ok).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Button(box, text="Cancelar", command=self._cancelar).pack(side=tk.LEFT, padx=5, pady=5)
        self.bind("<Return>", lambda e: self._ok())
        self.bind("<Escape>", lambda e: self._cancelar())
        box.pack(pady=5)

    def _ok(self):
        if not self._validar(): return
        self._aplicar()
        self.parent.focus_set()
        self.destroy()

    def _cancelar(self):
        self.resultado = None
        self.parent.focus_set()
        self.destroy()

    def _validar(self) -> bool:
        if not self.entry_descricao.get().strip():
            messagebox.showerror("Erro de Validação", "O campo 'Descrição' é obrigatório.", parent=self)
            return False
        return True

    def _aplicar(self):
        data_vencimento = None
        try:
            if CALENDARIO_DISPONIVEL:
                data_vencimento = self.entry_data.get_date().isoformat()
            else:
                data_str = self.entry_data.get()
                if data_str and data_str != "dd/mm/aaaa":
                    data_vencimento = datetime.strptime(data_str, "%d/%m/%Y").isoformat()
        except (ValueError, TypeError):
            data_vencimento = None
        self.resultado = {
            "descricao": self.entry_descricao.get().strip(),
            "data_vencimento": data_vencimento,
            "prioridade": int(self.combo_prioridade.get().split(":")[0]),
            "categoria": self.combo_categoria.get().strip() or None
        }