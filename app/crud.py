from sqlalchemy.orm import Session
from . import models, schemas


class EstoqueErro(Exception):
    """Erro de regra de negócio do estoque."""


def schema_para_dict(schema):
    """Compatível com Pydantic v1 e v2."""
    if hasattr(schema, "model_dump"):
        return schema.model_dump()
    return schema.dict()


def listar_produtos(db: Session):
    return db.query(models.Produto).order_by(models.Produto.nome.asc()).all()


def buscar_produto_por_codigo(db: Session, codigo: str):
    return db.query(models.Produto).filter(models.Produto.codigo == codigo).first()


def buscar_produto_por_id(db: Session, produto_id: int):
    return db.query(models.Produto).filter(models.Produto.id == produto_id).first()


def criar_produto(db: Session, produto: schemas.ProdutoCreate):
    existente = buscar_produto_por_codigo(db, produto.codigo)
    if existente:
        raise EstoqueErro("Já existe um produto com esse código.")

    novo_produto = models.Produto(**schema_para_dict(produto))
    db.add(novo_produto)
    db.commit()
    db.refresh(novo_produto)
    return novo_produto


def registrar_movimentacao(db: Session, movimento: schemas.MovimentacaoCreate):
    produto = buscar_produto_por_id(db, movimento.produto_id)
    if not produto:
        raise EstoqueErro("Produto não encontrado.")

    if movimento.tipo == "saida" and produto.estoque_atual < movimento.quantidade:
        raise EstoqueErro("Estoque insuficiente para essa saída.")

    if movimento.tipo == "entrada":
        produto.estoque_atual += movimento.quantidade
    elif movimento.tipo == "saida":
        produto.estoque_atual -= movimento.quantidade
    else:
        raise EstoqueErro("Tipo de movimentação inválido. Use entrada ou saida.")

    nova_movimentacao = models.Movimentacao(**schema_para_dict(movimento))
    db.add(nova_movimentacao)
    db.commit()
    db.refresh(nova_movimentacao)
    return nova_movimentacao


def gerar_relatorio(db: Session):
    produtos = listar_produtos(db)
    relatorio = []
    for produto in produtos:
        if produto.estoque_atual <= 0:
            status = "SEM ESTOQUE"
        elif produto.estoque_atual <= produto.estoque_minimo:
            status = "BAIXO"
        else:
            status = "OK"

        relatorio.append(
            {
                "id": produto.id,
                "codigo": produto.codigo,
                "nome": produto.nome,
                "categoria": produto.categoria,
                "preco_venda": produto.preco_venda,
                "estoque_atual": produto.estoque_atual,
                "estoque_minimo": produto.estoque_minimo,
                "status": status,
            }
        )
    return relatorio
