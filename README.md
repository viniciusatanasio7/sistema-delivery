# Sistema de Pedidos de Delivery

Sistema web para gerenciamento de pedidos de delivery, desenvolvido com Flask e SQLite para portfólio de desenvolvedor Python júnior.

## Funcionalidades

- Cadastro e organização de produtos por categorias
- Visualização do catálogo de produtos
- Carrinho de compras (usando sessão)
- Cadastro de clientes
- Finalização de pedidos
- Acompanhamento do status das entregas
- Consulta do histórico de pedidos

## Tecnologias

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- HTML, CSS, JavaScript
- Bootstrap 5 (CDN)

## Como montar e executar

1. Clone ou extraia o projeto e entre na pasta:

```bash
cd sistema_delivery
```

2. Crie e ative o ambiente virtual:

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. Instale as dependências:

```bash
pip install -r requirements.txt
```

4. Execute a aplicação:

```bash
python run.py
```

5. Acesse no navegador: http://127.0.0.1:5000

O banco de dados SQLite (`delivery.db`) será criado automaticamente na primeira execução, com alguns dados de exemplo para testes.

## Como testar

- Acesse o catálogo e adicione produtos ao carrinho.
- Cadastre um cliente ou use o existente.
- Finalize um pedido.
- Acompanhe e atualize o status dos pedidos.
- Consulte o histórico.
- Cadastre novas categorias e produtos.

## Estrutura do projeto

Veja a explicação no chat ou explore os arquivos.

## Licença

Projeto educacional para portfólio.
