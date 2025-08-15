# tarefas.py
# Parte 1/1
# Versão 3.2 - Lógica para registrar o status das sub-tarefas no histórico.

import datetime
import csv
import json
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any

from banco import DatabaseManager


# --- Dataclasses (inalterados) ---
@dataclass
class SubTarefa:
    id: int;
    tarefa_id: int;
    descricao: str;
    concluida: bool

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> 'SubTarefa':
        return cls(id=d['id'], tarefa_id=d['tarefa_id'], descricao=d['descricao'], concluida=bool(d['concluida']))


@dataclass
class Tarefa:
    id: int;
    descricao: str;
    concluida: bool;
    data_criacao: str
    data_vencimento: Optional[str] = None
    prioridade: int = 1
    categoria: Optional[str] = None
    sub_tarefas: List[SubTarefa] = field(default_factory=list)
    total_sub_tarefas: int = 0
    concluidas_sub_tarefas: int = 0

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> 'Tarefa':
        return cls(
            id=d['id'], descricao=d['descricao'], concluida=bool(d['concluida']),
            data_criacao=d['data_criacao'], data_vencimento=d.get('data_vencimento'),
            prioridade=d.get('prioridade', 1), categoria=d.get('categoria'),
            total_sub_tarefas=d.get('total_sub_tarefas', 0),
            concluidas_sub_tarefas=d.get('concluidas_sub_tarefas', 0)
        )


class GerenciadorTarefas:
    def __init__(self, db_path: str):
        self.db_manager = DatabaseManager(db_path)

    def _adicionar_log_historico(self, id_tarefa: int, acao: str, detalhes: str = ""):
        log = f"{acao}: {detalhes}" if detalhes else acao
        self.db_manager.adicionar_historico(id_tarefa, log)

    def adicionar_tarefa(self, dados: Dict[str, Any]) -> Optional[Tarefa]:
        dados_completos = {
            "descricao": dados.get("descricao"), "data_criacao": datetime.datetime.now().isoformat(),
            "data_vencimento": dados.get("data_vencimento"), "prioridade": dados.get("prioridade", 1),
            "categoria": dados.get("categoria")
        }
        id_tarefa = self.db_manager.adicionar_tarefa(dados_completos)
        if id_tarefa:
            self._adicionar_log_historico(id_tarefa, "Tarefa criada")
            return self.obter_tarefa_por_id(id_tarefa)
        return None

    def atualizar_tarefa(self, id_tarefa: int, novos_dados: Dict[str, Any]) -> bool:
        tarefa_antiga_row = self.db_manager.obter_tarefa_por_id(id_tarefa)
        if not tarefa_antiga_row: return False
        tarefa_antiga = Tarefa.from_dict(dict(tarefa_antiga_row))
        for chave, valor_novo in novos_dados.items():
            valor_antigo = getattr(tarefa_antiga, chave, None)
            if str(valor_antigo) != str(valor_novo):
                self._adicionar_log_historico(id_tarefa, f"Campo '{chave}' alterado",
                                              f"de '{valor_antigo}' para '{valor_novo}'")
        return self.db_manager.atualizar_tarefa(id_tarefa, novos_dados)

    def remover_tarefa(self, id_tarefa: int) -> bool:
        return self.db_manager.remover_tarefa(id_tarefa)

    def listar_tarefas(self, filtros: Dict[str, Any] = {}) -> List[Tarefa]:
        tarefas_raw = self.db_manager.listar_tarefas(filtros)
        return [Tarefa.from_dict(dict(row)) for row in tarefas_raw] if tarefas_raw else []

    def obter_tarefa_por_id(self, id_tarefa: int, carregar_sub_tarefas: bool = False) -> Optional[Tarefa]:
        tarefa_row = self.db_manager.obter_tarefa_por_id(id_tarefa)
        if not tarefa_row: return None
        tarefa = Tarefa.from_dict(dict(tarefa_row))
        if carregar_sub_tarefas:
            tarefa.sub_tarefas = self.listar_sub_tarefas_por_tarefa(tarefa.id)
        return tarefa

    def obter_historico_formatado(self, id_tarefa: int) -> List[str]:
        historico_raw = self.db_manager.obter_historico_tarefa(id_tarefa)
        logs_formatados = []
        if historico_raw:
            for log in historico_raw:
                timestamp = datetime.datetime.fromisoformat(log['timestamp'])
                data_hora = timestamp.strftime("%d/%m/%Y às %H:%M:%S")
                logs_formatados.append(f"[{data_hora}] - {log['alteracao']}")
        return logs_formatados

    def adicionar_sub_tarefa(self, id_tarefa: int, descricao: str) -> Optional[SubTarefa]:
        id_sub = self.db_manager.adicionar_sub_tarefa(id_tarefa, descricao)
        if id_sub:
            self._adicionar_log_historico(id_tarefa, f"Sub-tarefa adicionada: '{descricao}'")
            return SubTarefa(id=id_sub, tarefa_id=id_tarefa, descricao=descricao, concluida=False)
        return None

    # CORREÇÃO: Método agora recebe mais dados para criar um log claro.
    def atualizar_sub_tarefa(self, id_tarefa_pai: int, id_sub_tarefa: int, descricao_sub: str, dados: Dict[str, Any]):
        """Atualiza uma sub-tarefa e registra a mudança de status no histórico."""
        if 'concluida' in dados:
            novo_status_str = "marcada como concluída" if dados['concluida'] else "marcada como pendente"
            self._adicionar_log_historico(id_tarefa_pai, f"Sub-tarefa '{descricao_sub}' {novo_status_str}")

        return self.db_manager.atualizar_sub_tarefa(id_sub_tarefa, dados)

    def remover_sub_tarefa(self, id_tarefa_pai: int, id_sub_tarefa: int, descricao_sub: str):
        if self.db_manager.remover_sub_tarefa(id_sub_tarefa):
            self._adicionar_log_historico(id_tarefa_pai, f"Sub-tarefa removida: '{descricao_sub}'")
            return True
        return False

    def listar_sub_tarefas_por_tarefa(self, id_tarefa: int) -> List[SubTarefa]:
        sub_tarefas_raw = self.db_manager.listar_sub_tarefas_por_tarefa(id_tarefa)
        return [SubTarefa.from_dict(dict(row)) for row in sub_tarefas_raw] if sub_tarefas_raw else []

    def exportar_para_csv(self, caminho_arquivo: str):
        tarefas = self.listar_tarefas()
        if not tarefas: return
        with open(caminho_arquivo, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=asdict(tarefas[0]).keys())
            writer.writeheader()
            for tarefa in tarefas:
                writer.writerow(asdict(tarefa))

    def exportar_para_json(self, caminho_arquivo: str):
        tarefas = self.listar_tarefas()
        tarefas_com_sub = []
        for t in tarefas:
            t.sub_tarefas = self.listar_sub_tarefas_por_tarefa(t.id)
            tarefas_com_sub.append(asdict(t))
        with open(caminho_arquivo, 'w', encoding='utf-8') as f:
            json.dump(tarefas_com_sub, f, indent=4, ensure_ascii=False)

    def importar_de_csv(self, caminho_arquivo: str):
        with open(caminho_arquivo, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                dados_tarefa = {
                    'descricao': row.get('descricao'),
                    'data_vencimento': row.get('data_vencimento') or None,
                    'prioridade': int(row.get('prioridade', 1)),
                    'categoria': row.get('categoria') or None,
                }
                self.adicionar_tarefa(dados_tarefa)