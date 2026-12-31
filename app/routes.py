from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from .models import Categoria, Produto, Cliente, Pedido, ItemPedido
from . import db
from datetime import datetime

rotas = Blueprint('rotas', __name__)

@rotas.route('/')
def index():
    return render_template('index.html')

@rotas.route('/catalogo')
def catalogo():
    categoria_id = request.args.get('categoria', type=int)
    busca = request.args.get('busca', '')

    query = Produto.query
    if categoria_id:
        query = query.filter_by(categoria_id=categoria_id)
    if busca:
        query = query.filter(Produto.nome.ilike(f'%{busca}%'))

    produtos = query.order_by(Produto.nome).all()
    categorias = Categoria.query.order_by(Categoria.nome).all()

    grupos = {}
    for produto in produtos:
        cat = produto.categoria
        if cat.id not in grupos:
            grupos[cat.id] = {'categoria': cat, 'produtos': []}
        grupos[cat.id]['produtos'].append(produto)

    grupos_ordenados = sorted(grupos.values(), key=lambda g: g['categoria'].nome)

    return render_template('catalogo.html', grupos=grupos_ordenados, categorias=categorias,
                           categoria_selecionada=categoria_id, busca=busca)

@rotas.route('/adicionar-ao-carrinho/<int:produto_id>', methods=['POST'])
def adicionar_ao_carrinho(produto_id):
    quantidade = request.form.get('quantidade', 1, type=int)
    if quantidade < 1:
        quantidade = 1

    produto = Produto.query.get_or_404(produto_id)
    if produto.estoque < quantidade:
        flash('Estoque insuficiente para este produto.', 'erro')
        return redirect(url_for('rotas.catalogo'))

    carrinho = session.get('carrinho', {})
    carrinho[str(produto_id)] = carrinho.get(str(produto_id), 0) + quantidade
    session['carrinho'] = carrinho
    session.modified = True

    flash(f'{quantidade}x {produto.nome} adicionado ao carrinho.', 'sucesso')
    return redirect(url_for('rotas.catalogo'))

@rotas.route('/carrinho')
def carrinho():
    carrinho = session.get('carrinho', {})
    itens = []
    total = 0.0

    for produto_id_str, quantidade in carrinho.items():
        produto = Produto.query.get(int(produto_id_str))
        if produto:
            subtotal = produto.preco * quantidade
            itens.append({
                'produto': produto,
                'quantidade': quantidade,
                'subtotal': subtotal
            })
            total += subtotal

    return render_template('carrinho.html', itens=itens, total=total)

@rotas.route('/atualizar-carrinho/<int:produto_id>', methods=['POST'])
def atualizar_carrinho(produto_id):
    quantidade = request.form.get('quantidade', type=int)
    carrinho = session.get('carrinho', {})
    chave = str(produto_id)

    if quantidade is None or quantidade < 1:
        carrinho.pop(chave, None)
    else:
        produto = Produto.query.get(produto_id)
        if produto and produto.estoque >= quantidade:
            carrinho[chave] = quantidade
        else:
            flash('Quantidade maior que o estoque disponível.', 'erro')

    session['carrinho'] = carrinho
    session.modified = True
    return redirect(url_for('rotas.carrinho'))

@rotas.route('/remover-do-carrinho/<int:produto_id>')
def remover_do_carrinho(produto_id):
    carrinho = session.get('carrinho', {})
    carrinho.pop(str(produto_id), None)
    session['carrinho'] = carrinho
    session.modified = True
    flash('Item removido do carrinho.', 'sucesso')
    return redirect(url_for('rotas.carrinho'))

@rotas.route('/limpar-carrinho')
def limpar_carrinho():
    session.pop('carrinho', None)
    flash('Carrinho esvaziado.', 'sucesso')
    return redirect(url_for('rotas.carrinho'))

@rotas.route('/finalizar-pedido', methods=['GET', 'POST'])
def finalizar_pedido():
    carrinho = session.get('carrinho', {})
    if not carrinho:
        flash('Seu carrinho está vazio.', 'erro')
        return redirect(url_for('rotas.carrinho'))

    if request.method == 'POST':
        cliente_id = request.form.get('cliente_id', type=int)
        if not cliente_id:
            flash('Selecione um cliente.', 'erro')
            return redirect(url_for('rotas.finalizar_pedido'))

        cliente = Cliente.query.get_or_404(cliente_id)

        total = 0.0
        itens_para_salvar = []

        for produto_id_str, quantidade in list(carrinho.items()):
            try:
                produto_id = int(produto_id_str)
                quantidade = int(quantidade)
            except (TypeError, ValueError):
                continue

            if quantidade < 1:
                continue

            produto = Produto.query.get(produto_id)
            if not produto:
                flash('Um item do carrinho não existe mais. Limpe o carrinho e tente de novo.', 'erro')
                session.pop('carrinho', None)
                return redirect(url_for('rotas.catalogo'))

            if produto.estoque < quantidade:
                flash(f'Estoque insuficiente para {produto.nome}. Disponível: {produto.estoque}.', 'erro')
                return redirect(url_for('rotas.carrinho'))

            subtotal = produto.preco * quantidade
            total += subtotal
            itens_para_salvar.append((produto, quantidade))

        if not itens_para_salvar:
            flash('Carrinho inválido. Adicione os produtos de novo.', 'erro')
            session.pop('carrinho', None)
            return redirect(url_for('rotas.catalogo'))

        observacao = request.form.get('observacao', '').strip()
        pedido = Pedido(
            cliente_id=cliente.id,
            total=total,
            status='pendente',
            observacao=observacao or None
        )
        db.session.add(pedido)
        db.session.flush()

        for produto, quantidade in itens_para_salvar:
            item = ItemPedido(
                pedido_id=pedido.id,
                produto_id=produto.id,
                quantidade=quantidade,
                preco_unitario=produto.preco
            )
            db.session.add(item)
            produto.estoque -= quantidade

        db.session.commit()
        session.pop('carrinho', None)
        flash(f'Pedido #{pedido.id} finalizado com sucesso!', 'sucesso')
        return redirect(url_for('rotas.detalhe_pedido', pedido_id=pedido.id))

    clientes = Cliente.query.order_by(Cliente.nome).all()
    return render_template('finalizar_pedido.html', clientes=clientes)

@rotas.route('/clientes')
def clientes():
    busca = request.args.get('busca', '')
    query = Cliente.query
    if busca:
        query = query.filter(Cliente.nome.ilike(f'%{busca}%'))
    lista = query.order_by(Cliente.nome).all()
    return render_template('clientes.html', clientes=lista, busca=busca)

@rotas.route('/cliente/novo', methods=['GET', 'POST'])
def novo_cliente():
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        telefone = request.form.get('telefone', '').strip()
        endereco = request.form.get('endereco', '').strip()

        if not nome:
            flash('O nome do cliente é obrigatório.', 'erro')
            return redirect(url_for('rotas.novo_cliente'))

        cliente = Cliente(nome=nome, telefone=telefone, endereco=endereco)
        db.session.add(cliente)
        db.session.commit()
        flash('Cliente cadastrado com sucesso.', 'sucesso')
        return redirect(url_for('rotas.clientes'))

    return render_template('cliente_form.html', cliente=None)

@rotas.route('/cliente/editar/<int:cliente_id>', methods=['GET', 'POST'])
def editar_cliente(cliente_id):
    cliente = Cliente.query.get_or_404(cliente_id)
    if request.method == 'POST':
        cliente.nome = request.form.get('nome', '').strip()
        cliente.telefone = request.form.get('telefone', '').strip()
        cliente.endereco = request.form.get('endereco', '').strip()

        if not cliente.nome:
            flash('O nome do cliente é obrigatório.', 'erro')
            return redirect(url_for('rotas.editar_cliente', cliente_id=cliente.id))

        db.session.commit()
        flash('Cliente atualizado com sucesso.', 'sucesso')
        return redirect(url_for('rotas.clientes'))

    return render_template('cliente_form.html', cliente=cliente)

@rotas.route('/cliente/excluir/<int:cliente_id>')
def excluir_cliente(cliente_id):
    cliente = Cliente.query.get_or_404(cliente_id)
    if cliente.pedidos:
        flash('Não é possível excluir cliente com pedidos associados.', 'erro')
        return redirect(url_for('rotas.clientes'))
    db.session.delete(cliente)
    db.session.commit()
    flash('Cliente excluído.', 'sucesso')
    return redirect(url_for('rotas.clientes'))

@rotas.route('/pedidos')
def pedidos():
    status_filtro = request.args.get('status', '')
    busca = request.args.get('busca', '')
    query = Pedido.query
    if status_filtro:
        query = query.filter_by(status=status_filtro)
    if busca:
        try:
            pedido_id = int(busca)
            query = query.filter_by(id=pedido_id)
        except ValueError:
            pass
    lista = query.order_by(Pedido.data.desc()).all()
    return render_template('pedidos.html', pedidos=lista, status_filtro=status_filtro, busca=busca)

@rotas.route('/pedido/<int:pedido_id>')
def detalhe_pedido(pedido_id):
    pedido = Pedido.query.get_or_404(pedido_id)
    return render_template('pedido_detalhe.html', pedido=pedido)

@rotas.route('/pedido/atualizar-status/<int:pedido_id>', methods=['POST'])
def atualizar_status(pedido_id):
    pedido = Pedido.query.get_or_404(pedido_id)
    novo_status = request.form.get('status')
    status_validos = ['pendente', 'preparando', 'em_entrega', 'entregue', 'cancelado']

    if novo_status not in status_validos:
        flash('Status inválido.', 'erro')
        return redirect(url_for('rotas.detalhe_pedido', pedido_id=pedido.id))

    if novo_status == 'cancelado' and pedido.status != 'cancelado':
        for item in pedido.itens:
            item.produto.estoque += item.quantidade

    pedido.status = novo_status
    db.session.commit()
    flash('Status atualizado.', 'sucesso')
    return redirect(url_for('rotas.detalhe_pedido', pedido_id=pedido.id))

@rotas.route('/pedido/excluir/<int:pedido_id>')
def excluir_pedido(pedido_id):
    pedido = Pedido.query.get_or_404(pedido_id)

    if pedido.status != 'cancelado':
        for item in pedido.itens:
            if item.produto:
                item.produto.estoque += item.quantidade

    db.session.delete(pedido)
    db.session.commit()
    flash('Pedido excluído.', 'sucesso')
    return redirect(url_for('rotas.pedidos'))

@rotas.route('/produtos')
def produtos():
    categoria_id = request.args.get('categoria', type=int)
    busca = request.args.get('busca', '')
    query = Produto.query
    if categoria_id:
        query = query.filter_by(categoria_id=categoria_id)
    if busca:
        query = query.filter(Produto.nome.ilike(f'%{busca}%'))
    lista = query.order_by(Produto.nome).all()
    categorias = Categoria.query.order_by(Categoria.nome).all()
    return render_template('produtos.html', produtos=lista, categorias=categorias,
                           categoria_selecionada=categoria_id, busca=busca)

@rotas.route('/produto/novo', methods=['GET', 'POST'])
def novo_produto():
    categorias = Categoria.query.order_by(Categoria.nome).all()
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        descricao = request.form.get('descricao', '').strip()
        preco = request.form.get('preco', type=float)
        estoque = request.form.get('estoque', 0, type=int)
        categoria_id = request.form.get('categoria_id', type=int)

        if not nome or preco is None or preco < 0 or not categoria_id:
            flash('Preencha todos os campos obrigatórios corretamente.', 'erro')
            return redirect(url_for('rotas.novo_produto'))

        produto = Produto(nome=nome, descricao=descricao, preco=preco, estoque=estoque, categoria_id=categoria_id)
        db.session.add(produto)
        db.session.commit()
        flash('Produto cadastrado com sucesso.', 'sucesso')
        return redirect(url_for('rotas.produtos'))

    return render_template('produto_form.html', produto=None, categorias=categorias)

@rotas.route('/produto/editar/<int:produto_id>', methods=['GET', 'POST'])
def editar_produto(produto_id):
    produto = Produto.query.get_or_404(produto_id)
    categorias = Categoria.query.order_by(Categoria.nome).all()
    if request.method == 'POST':
        produto.nome = request.form.get('nome', '').strip()
        produto.descricao = request.form.get('descricao', '').strip()
        produto.preco = request.form.get('preco', type=float)
        produto.estoque = request.form.get('estoque', 0, type=int)
        produto.categoria_id = request.form.get('categoria_id', type=int)

        if not produto.nome or produto.preco is None or produto.preco < 0:
            flash('Dados inválidos.', 'erro')
            return redirect(url_for('rotas.editar_produto', produto_id=produto.id))

        db.session.commit()
        flash('Produto atualizado.', 'sucesso')
        return redirect(url_for('rotas.produtos'))

    return render_template('produto_form.html', produto=produto, categorias=categorias)

@rotas.route('/produto/excluir/<int:produto_id>')
def excluir_produto(produto_id):
    produto = Produto.query.get_or_404(produto_id)
    db.session.delete(produto)
    db.session.commit()
    flash('Produto excluído.', 'sucesso')
    return redirect(url_for('rotas.produtos'))

@rotas.route('/categorias')
def categorias():
    busca = request.args.get('busca', '')
    query = Categoria.query
    if busca:
        query = query.filter(Categoria.nome.ilike(f'%{busca}%'))
    lista = query.order_by(Categoria.nome).all()
    return render_template('categorias.html', categorias=lista, busca=busca)

@rotas.route('/categoria/nova', methods=['GET', 'POST'])
def nova_categoria():
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        if not nome:
            flash('Nome da categoria é obrigatório.', 'erro')
            return redirect(url_for('rotas.nova_categoria'))
        if Categoria.query.filter_by(nome=nome).first():
            flash('Categoria já existe.', 'erro')
            return redirect(url_for('rotas.nova_categoria'))
        categoria = Categoria(nome=nome)
        db.session.add(categoria)
        db.session.commit()
        flash('Categoria criada.', 'sucesso')
        return redirect(url_for('rotas.categorias'))
    return render_template('categoria_form.html', categoria=None)

@rotas.route('/categoria/editar/<int:categoria_id>', methods=['GET', 'POST'])
def editar_categoria(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        if not nome:
            flash('Nome da categoria é obrigatório.', 'erro')
            return redirect(url_for('rotas.editar_categoria', categoria_id=categoria.id))
        outra = Categoria.query.filter(Categoria.nome == nome, Categoria.id != categoria.id).first()
        if outra:
            flash('Já existe uma categoria com esse nome.', 'erro')
            return redirect(url_for('rotas.editar_categoria', categoria_id=categoria.id))
        categoria.nome = nome
        db.session.commit()
        flash('Categoria atualizada.', 'sucesso')
        return redirect(url_for('rotas.categorias'))
    return render_template('categoria_form.html', categoria=categoria)

@rotas.route('/categoria/excluir/<int:categoria_id>')
def excluir_categoria(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    if categoria.produtos:
        flash('Não é possível excluir categoria com produtos.', 'erro')
        return redirect(url_for('rotas.categorias'))
    db.session.delete(categoria)
    db.session.commit()
    flash('Categoria excluída.', 'sucesso')
    return redirect(url_for('rotas.categorias'))