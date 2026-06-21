from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field


class ProdutoBase(BaseModel):
    codigo: str = Field(..., min_length=1)
    nome: str = Field(..., min_length=1)
    categoria: Optional[str] = None
    preco_venda: float = 0.0
    estoque_minimo: int = 0


class ProdutoCreate(ProdutoBase):
    pass


class ProdutoResponse(ProdutoBase):
    id: int
    estoque_atual: int
    ativo: bool

    class Config:
        orm_mode = True
        from_attributes = True


class MovimentacaoCreate(BaseModel):
    produto_id: int
    tipo: Literal["entrada", "saida"]
    quantidade: int = Field(..., gt=0)
    observacao: Optional[str] = None


class MovimentacaoResponse(BaseModel):
    id: int
    produto_id: int
    tipo: str
    quantidade: int
    observacao: Optional[str]
    data_movimento: datetime

    class Config:
        orm_mode = True
        from_attributes = True


class RelatorioProduto(BaseModel):
    id: int
    codigo: str
    nome: str
    categoria: Optional[str]
    preco_venda: float
    estoque_atual: int
    estoque_minimo: int
    status: str
