# notificacoes.py
# Parte 1/1
# Módulo para verificar e exibir notificações de tarefas.

import tkinter as tk
from datetime import datetime, timedelta
from typing import List
from tarefas import Tarefa


class ServicoNotificacao:
    """
    Verifica tarefas e exibe notificações pop-up para prazos.
    """

    def __init__(self, root: tk.Tk):
        self.root = root
        self.notificacoes_ativas = []  # Para evitar spam de notificações

    def verificar_e_notificar(self, tarefas: List[Tarefa]):
        """
        Itera sobre as tarefas e dispara notificações para as que estão próximas do vencimento ou vencidas.
        """
        agora = datetime.now()

        for tarefa in tarefas:
            if tarefa.concluida or not tarefa.data_vencimento:
                continue

            if tarefa.id in self.notificacoes_ativas:
                continue  # Já notificamos sobre esta tarefa

            try:
                data_vencimento = datetime.fromisoformat(tarefa.data_vencimento)
            except (ValueError, TypeError):
                continue

            # Notificar se vencida
            if data_vencimento < agora:
                self._criar_notificacao(
                    tarefa,
                    f"Tarefa Vencida!",
                    f"A tarefa '{tarefa.descricao}' venceu em {data_vencimento.strftime('%d/%m/%Y')}.",
                    "#f44336"  # Vermelho
                )
                self.notificacoes_ativas.append(tarefa.id)

            # Notificar se vence em menos de 24 horas
            elif data_vencimento < agora + timedelta(hours=24):
                self._criar_notificacao(
                    tarefa,
                    f"Prazo Próximo!",
                    f"A tarefa '{tarefa.descricao}' vence em menos de 24 horas.",
                    "#FF9800"  # Laranja
                )
                self.notificacoes_ativas.append(tarefa.id)

    def _criar_notificacao(self, tarefa: Tarefa, titulo: str, mensagem: str, cor_bg: str):
        """Cria e exibe uma janela de notificação Toplevel."""
        notificacao = tk.Toplevel(self.root)
        notificacao.overrideredirect(True)  # Remove a barra de título e bordas
        notificacao.attributes("-topmost", True)  # Mantém a notificação no topo

        # Estilo
        notificacao.config(bg=cor_bg, padx=10, pady=10)

        lbl_titulo = tk.Label(notificacao, text=titulo, bg=cor_bg, fg="white", font=("Segoe UI", 10, "bold"))
        lbl_titulo.pack(anchor="w")

        lbl_msg = tk.Label(notificacao, text=mensagem, bg=cor_bg, fg="white", font=("Segoe UI", 9), wraplength=280,
                           justify="left")
        lbl_msg.pack(anchor="w", pady=(5, 0))

        # Posiciona no canto inferior direito da tela
        largura_tela = self.root.winfo_screenwidth()
        altura_tela = self.root.winfo_screenheight()
        largura_janela = 300
        altura_janela = 80
        x = largura_tela - largura_janela - 20
        y = altura_tela - altura_janela - 50 - (len(self.notificacoes_ativas) * (altura_janela + 5))
        notificacao.geometry(f"{largura_janela}x{altura_janela}+{x}+{y}")

        # Fecha a notificação após 7 segundos
        notificacao.after(7000, notificacao.destroy)