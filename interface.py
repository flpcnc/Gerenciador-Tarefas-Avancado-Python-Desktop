# interface.py
# Parte 1/1
# Versão 3.8 - Versão final com correção definitiva de todos os bugs.

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from typing import Optional, Dict, Any

from tarefas import GerenciadorTarefas
from dialogos import DialogoTarefa
from temas import TEMA_CLARO, TEMA_ESCURO
from notificacoes import ServicoNotificacao
from utils import mostrar_erro, mostrar_info

CONFIG_FILE = "config.json"


class App(tk.Tk):
    def __init__(self, gerenciador: GerenciadorTarefas):
        super().__init__()
        self.gerenciador = gerenciador
        self.servico_notificacao = ServicoNotificacao(self)

        self.user_config = self._carregar_config()
        self.tema_atual = TEMA_ESCURO if self.user_config.get("tema") == "escuro" else TEMA_CLARO

        self.title("Gerenciador de Tarefas Avançado")
        self.geometry("1200x700")

        self._configurar_layout()
        self._criar_widgets()
        self._criar_menu()

        self.aplicar_estilos_iniciais()
        self.atualizar_lista_tarefas()
        self._iniciar_verificacao_periodica()

    def _carregar_config(self) -> Dict[str, Any]:
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {"tema": "claro"}
        return {"tema": "claro"}

    def _salvar_config(self):
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.user_config, f, indent=4)
        except IOError as e:
            print(f"Erro ao salvar configuração: {e}")

    def _configurar_layout(self):
        self.grid_rowconfigure(0, weight=1);
        self.grid_columnconfigure(0, weight=1)
        self.paned_window = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        self.paned_window.grid(row=0, column=0, sticky="nsew")
        self.frame_principal = ttk.Frame(self.paned_window, style='TFrame')
        self.frame_principal.rowconfigure(1, weight=1);
        self.frame_principal.columnconfigure(0, weight=1)
        self.paned_window.add(self.frame_principal, weight=2)
        self.frame_detalhes = ttk.Frame(self.paned_window, style='TFrame')
        self.frame_detalhes.rowconfigure(1, weight=1);
        self.frame_detalhes.columnconfigure(0, weight=1)
        self.paned_window.add(self.frame_detalhes, weight=1)

    def _criar_menu(self):
        menu_bar = tk.Menu(self)
        self.configure(menu=menu_bar)
        menu_arquivo = tk.Menu(menu_bar, tearoff=0)
        menu_arquivo.add_command(label="Nova Tarefa...", command=self.abrir_dialogo_adicionar, accelerator="Ctrl+N")
        menu_arquivo.add_separator()
        menu_arquivo.add_command(label="Importar de CSV...", command=self.importar_csv)
        menu_arquivo.add_command(label="Exportar para CSV...", command=self.exportar_csv)
        menu_arquivo.add_command(label="Exportar para JSON...", command=self.exportar_json)
        menu_arquivo.add_separator()
        menu_arquivo.add_command(label="Sair", command=self.quit)
        menu_bar.add_cascade(label="Arquivo", menu=menu_arquivo)
        menu_visualizar = tk.Menu(menu_bar, tearoff=0)
        menu_visualizar.add_command(label="Alternar Tema", command=self.alternar_tema, accelerator="Ctrl+T")
        menu_visualizar.add_command(label="Atualizar Lista", command=self.atualizar_lista_tarefas, accelerator="F5")
        menu_bar.add_cascade(label="Visualizar", menu=menu_visualizar)
        self.bind_all("<Control-n>", lambda e: self.abrir_dialogo_adicionar())
        self.bind_all("<Control-t>", lambda e: self.alternar_tema())
        self.bind_all("<F5>", self.atualizar_lista_tarefas)

    def _criar_widgets(self):
        self._criar_frame_filtros();
        self._criar_frame_lista_tarefas();
        self._criar_frame_acoes();
        self._criar_frame_detalhes_tarefa()

    def _criar_frame_filtros(self):
        frame = ttk.LabelFrame(self.frame_principal, text="Filtros e Busca", style='TLabelframe')
        frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10);
        frame.columnconfigure(1, weight=1)
        ttk.Label(frame, text="Buscar:", style='TLabel').grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.filtro_texto = ttk.Entry(frame);
        self.filtro_texto.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        self.filtro_texto.bind("<KeyRelease>", self.atualizar_lista_tarefas)
        ttk.Label(frame, text="Status:", style='TLabel').grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.filtro_status = ttk.Combobox(frame, values=["Todos", "Pendentes", "Concluídas"], state="readonly")
        self.filtro_status.set("Todos");
        self.filtro_status.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        self.filtro_status.bind("<<ComboboxSelected>>", self.atualizar_lista_tarefas)
        ttk.Label(frame, text="Prioridade:", style='TLabel').grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.filtro_prioridade = ttk.Combobox(frame, values=["Todas", "1: Baixa", "2: Média", "3: Alta"],
                                              state="readonly")
        self.filtro_prioridade.set("Todas");
        self.filtro_prioridade.grid(row=1, column=3, padx=5, pady=5, sticky="ew")
        self.filtro_prioridade.bind("<<ComboboxSelected>>", self.atualizar_lista_tarefas)
        ttk.Button(frame, text="Limpar Filtros", command=self.limpar_filtros, style='TButton').grid(row=0, column=2,
                                                                                                    columnspan=2,
                                                                                                    padx=5, pady=5,
                                                                                                    sticky="e")

    def _criar_frame_lista_tarefas(self):
        frame = ttk.Frame(self.frame_principal, style='TFrame')
        frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10));
        frame.rowconfigure(0, weight=1);
        frame.columnconfigure(0, weight=1)
        self.lista_tarefas = tk.Listbox(frame, selectmode=tk.SINGLE, font=("Segoe UI Symbol", 12))
        self.lista_tarefas.grid(row=0, column=0, sticky="nsew")
        self.lista_tarefas.bind("<<ListboxSelect>>", self.mostrar_detalhes_selecionados)
        self.lista_tarefas.bind("<Double-1>", lambda e: self.abrir_dialogo_editar())
        self.lista_tarefas.bind("<Delete>", lambda e: self.remover_tarefa_selecionada())
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.lista_tarefas.yview)
        scrollbar.grid(row=0, column=1, sticky="ns");
        self.lista_tarefas.config(yscrollcommand=scrollbar.set)

    def _criar_frame_acoes(self):
        self.frame_acoes = ttk.Frame(self.frame_principal, style='TFrame')
        self.frame_acoes.grid(row=2, column=0, sticky="ew", padx=10, pady=5)
        tk.Button(self.frame_acoes, text="Nova Tarefa", command=self.abrir_dialogo_adicionar, name="btn_add").pack(
            side=tk.LEFT, padx=5)
        tk.Button(self.frame_acoes, text="Editar Tarefa", command=self.abrir_dialogo_editar, name="btn_edit").pack(
            side=tk.LEFT, padx=5)
        tk.Button(self.frame_acoes, text="Remover", command=self.remover_tarefa_selecionada, name="btn_remove").pack(
            side=tk.RIGHT, padx=5)
        tk.Button(self.frame_acoes, text="Pendente", command=self.marcar_tarefa_pendente, name="btn_pending").pack(
            side=tk.RIGHT, padx=5)
        tk.Button(self.frame_acoes, text="Concluir", command=self.marcar_tarefa_concluida, name="btn_complete").pack(
            side=tk.RIGHT, padx=5)

    def _criar_frame_detalhes_tarefa(self):
        frame = ttk.LabelFrame(self.frame_detalhes, text="Detalhes da Tarefa", style='TLabelframe')
        frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10);
        frame.columnconfigure(0, weight=1)
        self.detalhes_texto = tk.Text(frame, height=8, state="disabled", wrap="word", font=("Segoe UI", 10))
        self.detalhes_texto.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        frame_hist = ttk.LabelFrame(self.frame_detalhes, text="Histórico de Alterações", style='TLabelframe')
        frame_hist.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10));
        frame_hist.rowconfigure(0, weight=1);
        frame_hist.columnconfigure(0, weight=1)
        self.historico_lista = tk.Listbox(frame_hist, font=("Segoe UI", 9))
        self.historico_lista.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        hist_scroll = ttk.Scrollbar(frame_hist, orient=tk.VERTICAL, command=self.historico_lista.yview)
        hist_scroll.grid(row=0, column=1, sticky="ns");
        self.historico_lista.config(yscrollcommand=hist_scroll.set)

    def alternar_tema(self):
        self.tema_atual = TEMA_ESCURO if self.tema_atual == TEMA_CLARO else TEMA_CLARO
        self.user_config["tema"] = "escuro" if self.tema_atual == TEMA_ESCURO else "claro"
        self._salvar_config()
        self.aplicar_estilos_iniciais()

    def aplicar_estilos_iniciais(self):
        self.style = ttk.Style();
        self.style.theme_use('clam')
        tema = self.tema_atual;
        self.configure(bg=tema["app"]["bg"])
        self.style.configure('TFrame', background=tema["frame"]["bg"])
        self.style.configure('TLabelframe', background=tema["frame"]["bg"], foreground=tema["label"]["fg"],
                             font=tema["label"]["font"])
        self.style.configure('TLabelframe.Label', background=tema["frame"]["bg"], foreground=tema["label"]["fg"],
                             font=tema["label"]["font"])
        self.style.configure('TLabel', **tema["label"]);
        self.style.configure('TButton', **tema["button"]);
        self.style.configure('TEntry', **tema["entry"])
        self.lista_tarefas.config(**tema["listbox"]);
        self.detalhes_texto.config(bg=tema["listbox"]["bg"], fg=tema["listbox"]["fg"])
        self.historico_lista.config(bg=tema["listbox"]["bg"], fg=tema["listbox"]["fg"])
        button_colors = {"btn_add": "#4CAF50", "btn_edit": "#2196F3", "btn_remove": "#f44336",
                         "btn_complete": "#009688", "btn_pending": "#FFC107"}
        for name, widget in self.frame_acoes.children.items():
            if name in button_colors: widget.config(**tema["button_colorido"], bg=button_colors[name])

    def limpar_filtros(self):
        self.filtro_texto.delete(0, tk.END);
        self.filtro_status.set("Todos");
        self.filtro_prioridade.set("Todas")
        self.atualizar_lista_tarefas()

    def _obter_filtros_atuais(self) -> Dict[str, Any]:
        """Coleta os valores dos widgets de filtro de forma segura."""
        filtros = {}
        if texto := self.filtro_texto.get().strip(): filtros["texto"] = texto
        status_map = {"Pendentes": 0, "Concluídas": 1}
        if (status := self.filtro_status.get()) in status_map: filtros["status"] = status_map[status]

        # CORREÇÃO: Lógica defensiva para evitar o erro de conversão
        prioridade_selecionada = self.filtro_prioridade.get()
        if prioridade_selecionada != "Todas":
            try:
                filtros["prioridade"] = int(prioridade_selecionada.split(":")[0])
            except (ValueError, IndexError):
                pass  # Ignora filtro inválido
        return filtros

    def atualizar_lista_tarefas(self, event=None):
        filtros = self._obter_filtros_atuais();
        self.lista_tarefas.delete(0, tk.END)
        tarefas = self.gerenciador.listar_tarefas(filtros)
        prioridade_map = {1: "↓", 2: "=", 3: "↑"};
        cor_prioridade = {1: "#2196F3", 2: "#FF9800", 3: "#f44336"}
        for tarefa in tarefas:
            status = "✔" if tarefa.concluida else "☐";
            prio_icon = prioridade_map.get(tarefa.prioridade, "")
            sub_progresso = f"({tarefa.concluidas_sub_tarefas}/{tarefa.total_sub_tarefas})" if tarefa.total_sub_tarefas > 0 else ""
            texto_item = f"{tarefa.id:<4} {status} [{prio_icon}] {sub_progresso} {tarefa.descricao}".strip()
            self.lista_tarefas.insert(tk.END, texto_item)
            if tarefa.concluida:
                self.lista_tarefas.itemconfig(tk.END, self.tema_atual["listbox_concluida"])
            else:
                self.lista_tarefas.itemconfig(tk.END, fg=cor_prioridade.get(tarefa.prioridade,
                                                                            self.tema_atual["listbox"]["fg"]))
        self.mostrar_detalhes_selecionados()

    def _get_id_selecionado(self) -> Optional[int]:
        indices = self.lista_tarefas.curselection()
        if not indices: return None
        try:
            return int(self.lista_tarefas.get(indices[0]).split(" ")[0])
        except (ValueError, IndexError):
            return None

    def marcar_tarefa_concluida(self):
        id_tarefa = self._get_id_selecionado()
        if id_tarefa is None: mostrar_erro("Nenhuma Tarefa", "Selecione uma tarefa para marcar como concluída."); return
        self.gerenciador.atualizar_tarefa(id_tarefa, {"concluida": 1});
        self.atualizar_lista_tarefas()

    def marcar_tarefa_pendente(self):
        id_tarefa = self._get_id_selecionado()
        if id_tarefa is None: mostrar_erro("Nenhuma Tarefa", "Selecione uma tarefa para marcar como pendente."); return
        self.gerenciador.atualizar_tarefa(id_tarefa, {"concluida": 0});
        self.atualizar_lista_tarefas()

    def abrir_dialogo_adicionar(self):
        dialogo = DialogoTarefa(self, titulo="Adicionar Nova Tarefa", gerenciador=self.gerenciador)
        if dialogo.resultado is not None:
            self.gerenciador.adicionar_tarefa(dialogo.resultado)
            self.atualizar_lista_tarefas()

    def abrir_dialogo_editar(self):
        id_tarefa = self._get_id_selecionado()
        if id_tarefa is None: mostrar_erro("Nenhuma Tarefa", "Selecione uma tarefa para editar."); return
        tarefa = self.gerenciador.obter_tarefa_por_id(id_tarefa, carregar_sub_tarefas=True)
        if tarefa:
            dialogo = DialogoTarefa(self, titulo="Editar Tarefa", gerenciador=self.gerenciador, tarefa=tarefa)
            if dialogo.resultado is not None:
                self.gerenciador.atualizar_tarefa(id_tarefa, dialogo.resultado)
            self.atualizar_lista_tarefas()

    def remover_tarefa_selecionada(self):
        id_tarefa = self._get_id_selecionado()
        if id_tarefa is None: mostrar_erro("Nenhuma Tarefa", "Selecione uma tarefa para remover."); return
        if messagebox.askyesno("Confirmar Remoção",
                               "Tem certeza que deseja remover esta tarefa e todo o seu histórico?"):
            self.gerenciador.remover_tarefa(id_tarefa);
            self.atualizar_lista_tarefas()

    def mostrar_detalhes_selecionados(self, event=None):
        self.detalhes_texto.config(state="normal");
        self.detalhes_texto.delete("1.0", tk.END);
        self.historico_lista.delete(0, tk.END)
        id_tarefa = self._get_id_selecionado()
        if id_tarefa is None: self.detalhes_texto.config(state="disabled"); return
        tarefa = self.gerenciador.obter_tarefa_por_id(id_tarefa)
        if tarefa:
            from datetime import datetime
            vencimento = datetime.fromisoformat(tarefa.data_vencimento).strftime(
                "%d/%m/%Y") if tarefa.data_vencimento else "N/A"
            criacao = datetime.fromisoformat(tarefa.data_criacao).strftime("%d/%m/%Y")
            prioridade_map = {1: "Baixa", 2: "Média", 3: "Alta"}
            sub_progresso = f"Progresso do Checklist: {tarefa.concluidas_sub_tarefas} de {tarefa.total_sub_tarefas} concluídas.\n" if tarefa.total_sub_tarefas > 0 else ""
            detalhes = (f"ID: {tarefa.id}\nStatus: {'Concluída' if tarefa.concluida else 'Pendente'}\n"
                        f"Prioridade: {prioridade_map.get(tarefa.prioridade, 'N/A')}\nCategoria: {tarefa.categoria or 'N/A'}\n"
                        f"Criada em: {criacao}\nVencimento: {vencimento}\n{sub_progresso}")
            self.detalhes_texto.insert("1.0", detalhes)
            historico = self.gerenciador.obter_historico_formatado(id_tarefa)
            for log in historico: self.historico_lista.insert(tk.END, log)
        self.detalhes_texto.config(state="disabled")

    def _iniciar_verificacao_periodica(self):
        tarefas = self.gerenciador.listar_tarefas({"status": 0})
        self.servico_notificacao.verificar_e_notificar(tarefas)
        self.after(300000, self._iniciar_verificacao_periodica)

    def importar_csv(self):
        caminho = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if not caminho: return
        try:
            self.gerenciador.importar_de_csv(caminho)
            self.atualizar_lista_tarefas()
            mostrar_info("Sucesso", "Tarefas importadas com sucesso!")
        except Exception as e:
            mostrar_erro("Erro de Importação", f"Não foi possível importar o arquivo:\n{e}")

    def exportar_csv(self):
        caminho = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
        if not caminho: return
        self.gerenciador.exportar_para_csv(caminho)
        mostrar_info("Sucesso", f"Tarefas exportadas para:\n{caminho}")

    def exportar_json(self):
        caminho = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON Files", "*.json")])
        if not caminho: return
        self.gerenciador.exportar_para_json(caminho)
        mostrar_info("Sucesso", f"Tarefas exportadas para:\n{caminho}")


if __name__ == "__main__":
    try:
        db_manager = GerenciadorTarefas("tarefas_v3.db")
        app = App(db_manager)
        app.mainloop()
    except Exception as e:
        mostrar_erro("Erro Crítico na Aplicação", str(e))