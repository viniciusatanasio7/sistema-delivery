from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

def criar_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'chave-secreta-delivery-2026'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///delivery.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    from . import models
    from .routes import rotas
    app.register_blueprint(rotas)

    with app.app_context():
        db.create_all()
        if not models.Categoria.query.first():
            inserir_dados_exemplo()

    return app

def inserir_dados_exemplo():
    from .models import Categoria, Produto, Cliente

    cat_pizza = Categoria(nome='Pizzas')
    cat_lanche = Categoria(nome='Lanches')
    cat_bebida = Categoria(nome='Bebidas')
    db.session.add_all([cat_pizza, cat_lanche, cat_bebida])
    db.session.commit()

    produtos = [
        Produto(nome='Pizza Margherita', descricao='Molho de tomate, mussarela e manjericão', preco=45.90, estoque=20, categoria_id=cat_pizza.id),
        Produto(nome='Pizza Calabresa', descricao='Calabresa fatiada, cebola e azeitonas', preco=49.90, estoque=15, categoria_id=cat_pizza.id),
        Produto(nome='Hambúrguer Clássico', descricao='Pão, carne, queijo, alface e tomate', preco=28.50, estoque=30, categoria_id=cat_lanche.id),
        Produto(nome='X-Bacon', descricao='Hambúrguer com bacon crocante', preco=32.00, estoque=25, categoria_id=cat_lanche.id),
        Produto(nome='Refrigerante 2L', descricao='Coca-Cola, Guaraná ou Fanta', preco=12.00, estoque=40, categoria_id=cat_bebida.id),
        Produto(nome='Suco Natural 500ml', descricao='Laranja ou limão', preco=9.50, estoque=35, categoria_id=cat_bebida.id),
    ]
    db.session.add_all(produtos)

    cliente = Cliente(nome='João Silva', telefone='(64) 99999-0000', endereco='Rua das Flores, 123 - Centro')
    db.session.add(cliente)
    db.session.commit()