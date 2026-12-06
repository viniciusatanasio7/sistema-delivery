Sistema de Pedidos de Delivery

Sistema web simples para gerenciamento de pedidos de delivery, desenvolvido com Flask e SQLite. Projeto criado para compor portfólio de desenvolvedor Python júnior.

---------- Funcionalidades ----------

Cadastro, edição e exclusão de categorias e produtos.

Visualização do catálogo com busca e filtro por categoria.

Carrinho de compras com confirmação ao limpar.

Cadastro, edição e busca de clientes por nome.

Finalização de pedidos.

Acompanhamento, atualização de status e exclusão de pedidos.

Busca de pedidos por número e filtro por status.

Histórico de pedidos.

Controle de estoque (reduz ao finalizar pedido e devolve ao cancelar ou excluir).

---------- Tecnologias ----------

Python 3

Flask

Flask-SQLAlchemy

SQLite

Bootstrap 5

HTML, CSS e JavaScript

---------- Como rodar ----------

Clone o repositório:

git clone https://github.com/viniciusatanasio7/sistema-delivery.git

Entre na pasta do projeto:

cd sistema-delivery

Crie e ative o ambiente virtual:

Usando Windows: Crie o ambiente virtual com o comando "py -m venv venv", depois ative com o comando "venv\Scripts\activate"

Usando Linux/macOS: Crie o ambiente virtual com o comando "python3 -m venv venv", depois ative com o comando "source venv/bin/activate"

Instale as dependências:

pip install -r requirements.txt

Execute o projeto:

python run.py

Acesse pelo navegador:

http://localhost:5000

O banco de dados é criado automaticamente na primeira execução.

---------- Como testar ----------

Cadastre algumas categorias.

Cadastre produtos e defina o estoque.

Cadastre clientes.

Adicione produtos ao carrinho e finalize um pedido.

Atualize o status do pedido (pendente → preparando → em entrega → entregue).

Cancele um pedido e verifique se o estoque voltou.

Exclua um pedido e depois exclua o cliente.

Teste as buscas e filtros do catálogo, clientes, produtos e pedidos.