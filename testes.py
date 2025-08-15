# testes.py
# Parte 1/1
# Versão 2.2 - Testes unitários corrigidos para a lógica avançada.

import unittest
import json
import csv
from unittest.mock import patch, mock_open
from datetime import datetime

from banco import DatabaseManager
from tarefas import GerenciadorTarefas

class TestBancoDeDadosAvancado(unittest.TestCase):
    """Testa o DatabaseManager com a nova estrutura e conexão estável."""

    def setUp(self):
        self.db = DatabaseManager(":memory:")

    def tearDown(self):
        self.db.close()

    def test_criar_tabelas_avancadas(self):
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        nomes_tabelas = {row[0] for row in cursor.fetchall()}
        self.assertIn("tarefas", nomes_tabelas)
        self.assertIn("historico", nomes_tabelas)
        self.assertIn("sub_tarefas", nomes_tabelas)

    def test_adicionar_e_obter_tarefa_completa(self):
        dados_tarefa = {
            "descricao": "Teste completo", "data_criacao": datetime.now().isoformat(),
            "data_vencimento": datetime(2025, 12, 31).isoformat(),
            "prioridade": 3, "categoria": "Teste"
        }
        id_tarefa = self.db.adicionar_tarefa(dados_tarefa)
        self.assertIsNotNone(id_tarefa)
        tarefa_recuperada = self.db.obter_tarefa_por_id(id_tarefa)
        self.assertEqual(tarefa_recuperada['descricao'], "Teste completo")
        self.assertEqual(tarefa_recuperada['prioridade'], 3)

    def test_filtros_dinamicos(self):
        now = datetime.now().isoformat()
        self.db.adicionar_tarefa({"descricao": "Comprar pão", "data_criacao": now, "prioridade": 1, "categoria": "Pessoal", "data_vencimento": None})
        self.db.adicionar_tarefa({"descricao": "Relatório Python", "data_criacao": now, "prioridade": 3, "categoria": "Trabalho", "data_vencimento": None})
        id_tarefa_concluida = self.db.adicionar_tarefa({"descricao": "Fazer café", "data_criacao": now, "prioridade": 2, "categoria": "Pessoal", "data_vencimento": None})
        self.db.atualizar_tarefa(id_tarefa_concluida, {"concluida": 1})
        resultado = self.db.listar_tarefas(filtros={"texto": "Python"})
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0]['descricao'], "Relatório Python")

    def test_historico_e_sub_tarefas(self):
        id_tarefa = self.db.adicionar_tarefa({"descricao": "Tarefa com histórico", "data_criacao": datetime.now().isoformat(), "data_vencimento": None, "prioridade": 1, "categoria": None})
        self.assertIsNotNone(id_tarefa)
        self.db.adicionar_historico(id_tarefa, "Teste de log")
        self.db.adicionar_sub_tarefa(id_tarefa, "Primeira sub-tarefa")
        historico = self.db.obter_historico_tarefa(id_tarefa)
        sub_tarefas = self.db.listar_sub_tarefas_por_tarefa(id_tarefa)
        self.assertEqual(len(historico), 1)
        self.assertEqual(historico[0]['alteracao'], "Teste de log")
        self.assertEqual(len(sub_tarefas), 1)
        self.assertEqual(sub_tarefas[0]['descricao'], "Primeira sub-tarefa")


class TestGerenciadorTarefasAvancado(unittest.TestCase):
    """Testa a lógica de negócio avançada no GerenciadorTarefas."""

    def setUp(self):
        self.gerenciador = GerenciadorTarefas(":memory:")

    def tearDown(self):
        self.gerenciador.db_manager.close()

    def test_atualizar_tarefa_cria_historico(self):
        tarefa = self.gerenciador.adicionar_tarefa({"descricao": "Original", "prioridade": 1, "categoria": "A"})
        self.assertIsNotNone(tarefa)
        self.gerenciador.atualizar_tarefa(tarefa.id, {"descricao": "Modificada", "prioridade": 2})
        historico = self.gerenciador.obter_historico_formatado(tarefa.id)
        self.assertEqual(len(historico), 3)
        logs_str = "".join(historico)
        self.assertIn("Campo 'descricao' alterado", logs_str)
        self.assertIn("Campo 'prioridade' alterado", logs_str)

    @patch("tarefas.csv")
    @patch("builtins.open", new_callable=mock_open)
    def test_exportar_para_csv(self, mock_file, mock_csv):
        self.gerenciador.adicionar_tarefa({"descricao": "Exportar esta tarefa"})
        self.gerenciador.exportar_para_csv("dummy_path.csv")
        mock_file.assert_called_with("dummy_path.csv", 'w', newline='', encoding='utf-8')
        mock_csv.DictWriter.return_value.writeheader.assert_called_once()
        mock_csv.DictWriter.return_value.writerow.assert_called_once()

    @patch("tarefas.json")
    @patch("builtins.open", new_callable=mock_open)
    def test_exportar_para_json(self, mock_file, mock_json):
        self.gerenciador.adicionar_tarefa({"descricao": "Exportar para JSON"})
        self.gerenciador.exportar_para_json("dummy_path.json")
        mock_file.assert_called_with("dummy_path.json", 'w', encoding='utf-8')
        mock_json.dump.assert_called_once()
        self.assertEqual(len(mock_json.dump.call_args[0][0]), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)