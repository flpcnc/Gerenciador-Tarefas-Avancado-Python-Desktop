# Gerenciador de Tarefas Avançado (Desktop)

Este é um projeto completo de um Gerenciador de Tarefas de desktop com interface gráfica, desenvolvido em Python com Tkinter. A aplicação foi projetada com uma arquitetura modular e robusta, oferecendo funcionalidades avançadas para uma gestão de produtividade eficiente.

![Interface no Tema Claro](assets/Tema-Claro.png)
_Interface da aplicação no tema claro._

![Interface no Tema Escuro](assets/Tema-Escuro.png)
_Interface da aplicação no tema escuro._

## Funcionalidades Avançadas

-   **Gestão Detalhada de Tarefas**: Crie tarefas com descrição, prioridade (baixa, média, alta), categoria e data de vencimento.
-   **Sub-tarefas (Checklist)**: Adicione uma lista de verificação de sub-tarefas a qualquer tarefa principal e acompanhe o progresso.
-   **Tema Claro e Escuro**: Alterne dinamicamente entre um tema claro e um escuro para melhor conforto visual. Sua preferência é salva para a próxima vez que abrir o app.
-   **Busca e Filtros Dinâmicos**: Encontre tarefas rapidamente usando a busca por texto ou filtre a lista por status (pendentes, concluídas) e prioridade.
-   **Painel de Detalhes e Histórico**: Selecione uma tarefa para ver todos os seus detalhes e um histórico completo de todas as alterações, incluindo criação, modificações e conclusão de sub-tarefas.
-   **Notificações de Prazo**: Receba notificações de desktop não-intrusivas para tarefas que estão vencidas ou com prazo vencendo em menos de 24 horas.
-   **Importação e Exportação**: Exporte todas as suas tarefas para os formatos **CSV** ou **JSON**, e importe tarefas a partir de arquivos CSV.
-   **Interface Responsiva**: O layout se adapta a diferentes tamanhos de janela, permitindo que você ajuste o espaço entre a lista de tarefas e o painel de detalhes.
-   **Atalhos de Teclado**: Agilize seu fluxo de trabalho com atalhos para as ações mais comuns.

## Estrutura do Projeto

O projeto segue uma arquitetura em camadas para garantir a separação de responsabilidades e facilitar a manutenção:

-   **`interface.py` (Apresentação)**: Constrói e gerencia toda a interface gráfica com Tkinter, captura eventos do usuário e orquestra as chamadas para a camada de lógica.
-   **`tarefas.py` (Lógica de Negócio)**: Contém o `GerenciadorTarefas`, que implementa toda a lógica da aplicação (adicionar/editar tarefas, registrar histórico, exportar dados) sem conhecer os detalhes da interface ou do banco de dados.
-   **`banco.py` (Acesso a Dados)**: Isola toda a comunicação com o banco de dados SQLite. É o único módulo que executa queries SQL.
-   **`dialogos.py`**: Define as janelas de diálogo customizadas para adicionar e editar tarefas e sub-tarefas.
-   **`temas.py`**: Centraliza as configurações de estilo para os temas claro e escuro.
-   **`notificacoes.py`**: Gerencia a lógica para verificar e exibir as notificações de prazo.
-   **`utils.py`**: Funções auxiliares, como exibição de mensagens de erro.
-   **`testes.py`**: Testes unitários abrangentes que garantem a estabilidade e o correto funcionamento das camadas de lógica e de dados.

## Requisitos

-   **Python 3.11 ou superior.**
-   **tkcalendar** (opcional, mas recomendado): Para uma melhor experiência ao selecionar datas.
    ```bash
    pip install tkcalendar
    ```
    _Se não for instalado, um campo de texto simples será usado para as datas._

## Como Executar a Aplicação

1.  **Salve todos os arquivos** do projeto no mesmo diretório.
2.  (Opcional) Crie e ative um ambiente virtual:
    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\activate
    # macOS/Linux
    source .venv/bin/activate
    ```
3.  (Opcional) Instale a dependência recomendada:
    ```bash
    pip install tkcalendar
    ```
4.  Execute o arquivo de interface a partir do seu terminal:
    ```bash
    python interface.py
    ```
5.  A aplicação será iniciada. Um arquivo de banco de dados `tarefas_v3.db` e um arquivo de configuração `config.json` serão criados automaticamente no mesmo diretório.

## Atalhos de Teclado

-   `Ctrl + N`: Abrir diálogo para adicionar uma nova tarefa.
-   `Ctrl + T`: Alternar entre o tema claro e escuro.
-   `F5`: Atualizar a lista de tarefas.
-   `Delete`: Remover a tarefa selecionada (após confirmação).
-   `Duplo-clique` em uma tarefa: Abrir diálogo para editar a tarefa.

## Como Executar os Testes

Para garantir que toda a lógica do backend está funcionando corretamente, execute os testes unitários:

```bash
python testes.py