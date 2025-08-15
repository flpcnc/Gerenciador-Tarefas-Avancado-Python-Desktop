# banco.py
# Parte 1/1
# Versão 3.2 - Gerenciamento de conexão corrigido para estabilidade e testes.

import sqlite3
import datetime
from typing import List, Tuple, Any, Optional, Dict


class DatabaseManager:
    """
    Gerencia todas as interações com o banco de dados SQLite.
    Versão 3.2: Gerenciamento de conexão robusto.
    """

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = None
        self.connect()
        self._criar_tabelas()

    def connect(self):
        """Estabelece a conexão com o banco de dados."""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.execute("PRAGMA foreign_keys = ON;")
            self.conn.row_factory = sqlite3.Row
        except sqlite3.Error as e:
            print(f"Erro ao conectar ao banco de dados: {e}")
            raise

    def close(self):
        """Fecha a conexão com o banco de dados."""
        if self.conn:
            self.conn.close()
            self.conn = None

    def _executar_query(self, query: str, params: Tuple = (), fetch: str = "none") -> Any:
        """Executa uma query SQL usando a conexão existente."""
        if not self.conn:
            raise Exception("Não conectado ao banco de dados. Chame connect() primeiro.")
        try:
            cursor = self.conn.cursor()
            cursor.execute(query, params)

            if fetch == "one":
                return cursor.fetchone()
            elif fetch == "all":
                return cursor.fetchall()
            else:
                self.conn.commit()
                return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Erro de banco de dados: {e}\nQuery: {query}")
            return None

    def _criar_tabelas(self) -> None:
        """Cria todas as tabelas necessárias se elas não existirem."""
        queries = [
            """
            CREATE TABLE IF NOT EXISTS tarefas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                descricao TEXT NOT NULL,
                concluida INTEGER NOT NULL DEFAULT 0,
                data_criacao TEXT NOT NULL,
                data_vencimento TEXT,
                prioridade INTEGER DEFAULT 1,
                categoria TEXT
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS historico (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tarefa_id INTEGER NOT NULL,
                alteracao TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (tarefa_id) REFERENCES tarefas (id) ON DELETE CASCADE
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS sub_tarefas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tarefa_id INTEGER NOT NULL,
                descricao TEXT NOT NULL,
                concluida INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (tarefa_id) REFERENCES tarefas (id) ON DELETE CASCADE
            );
            """
        ]
        for query in queries:
            self._executar_query(query)

    # --- O resto dos métodos permanece exatamente o mesmo ---
    def adicionar_tarefa(self, dados: Dict[str, Any]) -> Optional[int]:
        query = "INSERT INTO tarefas (descricao, data_criacao, data_vencimento, prioridade, categoria) VALUES (:descricao, :data_criacao, :data_vencimento, :prioridade, :categoria);"
        return self._executar_query(query, dados)

    def atualizar_tarefa(self, id_tarefa: int, dados: Dict[str, Any]) -> bool:
        campos = ", ".join([f"{chave} = :{chave}" for chave in dados.keys()])
        query = f"UPDATE tarefas SET {campos} WHERE id = :id_tarefa;"
        dados['id_tarefa'] = id_tarefa
        self._executar_query(query, dados)
        return True

    def remover_tarefa(self, id_tarefa: int) -> bool:
        self._executar_query("DELETE FROM tarefas WHERE id = ?;", (id_tarefa,))
        return True

    def obter_tarefa_por_id(self, id_tarefa: int) -> Optional[sqlite3.Row]:
        return self._executar_query("SELECT * FROM tarefas WHERE id = ?;", (id_tarefa,), fetch="one")

    def listar_tarefas(self, filtros: Dict[str, Any] = {}) -> List[sqlite3.Row]:
        query = "SELECT t.*, (SELECT COUNT(*) FROM sub_tarefas st WHERE st.tarefa_id = t.id) as total_sub_tarefas, (SELECT COUNT(*) FROM sub_tarefas st WHERE st.tarefa_id = t.id AND st.concluida = 1) as concluidas_sub_tarefas FROM tarefas t"
        condicoes, params = [], {}
        if texto := filtros.get("texto"):
            condicoes.append("t.descricao LIKE :texto")
            params["texto"] = f"%{texto}%"
        if (status := filtros.get("status")) is not None:
            condicoes.append("t.concluida = :status")
            params["status"] = status
        if categoria := filtros.get("categoria"):
            condicoes.append("t.categoria = :categoria")
            params["categoria"] = categoria
        if prioridade := filtros.get("prioridade"):
            condicoes.append("t.prioridade = :prioridade")
            params["prioridade"] = prioridade
        if condicoes:
            query += " WHERE " + " AND ".join(condicoes)
        query += " ORDER BY t.concluida ASC, t.prioridade DESC, t.data_vencimento ASC;"
        return self._executar_query(query, params, fetch="all")

    def adicionar_historico(self, id_tarefa: int, alteracao: str) -> None:
        timestamp = datetime.datetime.now().isoformat()
        query = "INSERT INTO historico (tarefa_id, alteracao, timestamp) VALUES (?, ?, ?);"
        self._executar_query(query, (id_tarefa, alteracao, timestamp))

    def obter_historico_tarefa(self, id_tarefa: int) -> List[sqlite3.Row]:
        query = "SELECT alteracao, timestamp FROM historico WHERE tarefa_id = ? ORDER BY timestamp DESC;"
        return self._executar_query(query, (id_tarefa,), fetch="all")

    def adicionar_sub_tarefa(self, id_tarefa: int, descricao: str) -> Optional[int]:
        query = "INSERT INTO sub_tarefas (tarefa_id, descricao) VALUES (?, ?);"
        return self._executar_query(query, (id_tarefa, descricao))

    def atualizar_sub_tarefa(self, id_sub_tarefa: int, dados: Dict[str, Any]) -> bool:
        campos = ", ".join([f"{chave} = :{chave}" for chave in dados.keys()])
        query = f"UPDATE sub_tarefas SET {campos} WHERE id = :id_sub_tarefa;"
        dados['id_sub_tarefa'] = id_sub_tarefa
        self._executar_query(query, dados)
        return True

    def remover_sub_tarefa(self, id_sub_tarefa: int) -> bool:
        self._executar_query("DELETE FROM sub_tarefas WHERE id = ?;", (id_sub_tarefa,))
        return True

    def listar_sub_tarefas_por_tarefa(self, id_tarefa: int) -> List[sqlite3.Row]:
        query = "SELECT * FROM sub_tarefas WHERE tarefa_id = ? ORDER BY id;"
        return self._executar_query(query, (id_tarefa,), fetch="all")