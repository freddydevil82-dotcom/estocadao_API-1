from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class Produto(Base):
    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String, unique=True, index=True, nullable=False)
    nome = Column(String, index=True, nullable=False)
    categoria = Column(String, nullable=True)
    preco_venda = Column(Float, default=0.0)
    estoque_atual = Column(Integer, default=0)
    estoque_minimo = Column(Integer, default=0)
    ativo = Column(Boolean, default=True)

    movimentacoes = relationship("Movimentacao", back_populates="produto")


class Movimentacao(Base):
    __tablename__ = "movimentacoes"

    id = Column(Integer, primary_key=True, index=True)
    produto_id = Column(Integer, ForeignKey("produtos.id"), nullable=False)
    tipo = Column(String, nullable=False)  # entrada ou saida
    quantidade = Column(Integer, nullable=False)
    observacao = Column(String, nullable=True)
    data_movimento = Column(DateTime, default=datetime.utcnow)

    produto = relationship("Produto", back_populates="movimentacoes")
