from typing import List
from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from pathlib import Path

from . import auth, crud, models, schemas
from .database import Base, engine, get_db

app = FastAPI(title="Estocadão - API de Estoque", version="1.0.0")

BASE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Cria as tabelas do SQLite ao iniciar o projeto.
Base.metadata.create_all(bind=engine)


def render_template(request: Request, nome_template: str, contexto: dict | None = None, status_code: int = 200):
    """Renderiza HTML funcionando em versões novas e antigas do Starlette/FastAPI.

    Algumas versões novas mudaram a ordem dos parâmetros do TemplateResponse.
    Essa função evita o erro 500: TypeError: unhashable type: 'dict'.
    """
    contexto = contexto or {}
    contexto.setdefault("request", request)

    try:
        # FastAPI/Starlette mais novos
        return templates.TemplateResponse(
            request=request,
            name=nome_template,
            context=contexto,
            status_code=status_code,
        )
    except TypeError:
        # FastAPI/Starlette mais antigos
        return templates.TemplateResponse(
            nome_template,
            contexto,
            status_code=status_code,
        )


@app.on_event("startup")
def iniciar_banco():
    Base.metadata.create_all(bind=engine)


# -------------------------
# ROTAS DAS TELAS HTML
# -------------------------

@app.get("/", include_in_schema=False)
def raiz(request: Request):
    if auth.usuario_logado(request):
        return RedirectResponse(url="/dashboard", status_code=303)
    return RedirectResponse(url="/login", status_code=303)


@app.get("/login", response_class=HTMLResponse, include_in_schema=False)
def tela_login(request: Request):
    return render_template(request, "login.html", {"erro": None})


@app.post("/login", include_in_schema=False)
def entrar(
    request: Request,
    usuario: str = Form(...),
    senha: str = Form(...),
):
    if not auth.conferir_login(usuario, senha):
        return render_template(
            request,
            "login.html",
            {"erro": "Usuário ou senha inválidos."},
            status_code=401,
        )

    resposta = RedirectResponse(url="/dashboard", status_code=303)
    resposta.set_cookie(auth.COOKIE_LOGIN, "sim", httponly=True)
    return resposta


@app.get("/logout", include_in_schema=False)
def sair():
    resposta = RedirectResponse(url="/login", status_code=303)
    resposta.delete_cookie(auth.COOKIE_LOGIN)
    return resposta


@app.get("/dashboard", response_class=HTMLResponse, include_in_schema=False)
def dashboard(request: Request):
    if not auth.usuario_logado(request):
        return auth.redirecionar_login()

    return render_template(request, "dashboard.html")


@app.get("/produtos", response_class=HTMLResponse, include_in_schema=False)
def tela_produtos(request: Request, db: Session = Depends(get_db)):
    if not auth.usuario_logado(request):
        return auth.redirecionar_login()

    produtos = crud.listar_produtos(db)
    return render_template(
        request,
        "produtos.html",
        {"produtos": produtos, "erro": None, "sucesso": None},
    )


@app.post("/produtos", response_class=HTMLResponse, include_in_schema=False)
def cadastrar_produto_tela(
    request: Request,
    codigo: str = Form(...),
    nome: str = Form(...),
    categoria: str = Form(""),
    preco_venda: float = Form(0),
    estoque_minimo: int = Form(0),
    db: Session = Depends(get_db),
):
    if not auth.usuario_logado(request):
        return auth.redirecionar_login()

    try:
        produto = schemas.ProdutoCreate(
            codigo=codigo,
            nome=nome,
            categoria=categoria,
            preco_venda=preco_venda,
            estoque_minimo=estoque_minimo,
        )
        crud.criar_produto(db, produto)
        sucesso = "Produto cadastrado com sucesso."
        erro = None
    except Exception as exc:
        sucesso = None
        erro = str(exc)

    produtos = crud.listar_produtos(db)
    return render_template(
        request,
        "produtos.html",
        {"produtos": produtos, "erro": erro, "sucesso": sucesso},
    )


@app.get("/movimentacao", response_class=HTMLResponse, include_in_schema=False)
def tela_movimentacao(
    request: Request,
    tipo: str = "entrada",
    db: Session = Depends(get_db),
):
    if not auth.usuario_logado(request):
        return auth.redirecionar_login()

    produtos = crud.listar_produtos(db)
    tipo = tipo if tipo in ["entrada", "saida"] else "entrada"
    return render_template(
        request,
        "movimentacao.html",
        {
            "produtos": produtos,
            "tipo": tipo,
            "erro": None,
            "sucesso": None,
        },
    )


@app.post("/movimentacao", response_class=HTMLResponse, include_in_schema=False)
def registrar_movimentacao_tela(
    request: Request,
    produto_id: int = Form(...),
    tipo: str = Form(...),
    quantidade: int = Form(...),
    observacao: str = Form(""),
    db: Session = Depends(get_db),
):
    if not auth.usuario_logado(request):
        return auth.redirecionar_login()

    try:
        movimento = schemas.MovimentacaoCreate(
            produto_id=produto_id,
            tipo=tipo,
            quantidade=quantidade,
            observacao=observacao,
        )
        crud.registrar_movimentacao(db, movimento)
        sucesso = "Movimentação registrada com sucesso."
        erro = None
    except Exception as exc:
        sucesso = None
        erro = str(exc)

    produtos = crud.listar_produtos(db)
    return render_template(
        request,
        "movimentacao.html",
        {
            "produtos": produtos,
            "tipo": tipo,
            "erro": erro,
            "sucesso": sucesso,
        },
    )


@app.get("/relatorio", response_class=HTMLResponse, include_in_schema=False)
def tela_relatorio(request: Request, db: Session = Depends(get_db)):
    if not auth.usuario_logado(request):
        return auth.redirecionar_login()

    relatorio = crud.gerar_relatorio(db)
    return render_template(request, "relatorio.html", {"relatorio": relatorio})


# -------------------------
# ROTAS DE API JSON
# -------------------------

@app.get("/api/produtos", response_model=List[schemas.ProdutoResponse])
def api_listar_produtos(db: Session = Depends(get_db)):
    return crud.listar_produtos(db)


@app.post("/api/produtos", response_model=schemas.ProdutoResponse)
def api_criar_produto(produto: schemas.ProdutoCreate, db: Session = Depends(get_db)):
    return crud.criar_produto(db, produto)


@app.post("/api/movimentacoes", response_model=schemas.MovimentacaoResponse)
def api_criar_movimentacao(movimento: schemas.MovimentacaoCreate, db: Session = Depends(get_db)):
    return crud.registrar_movimentacao(db, movimento)


@app.get("/api/relatorio", response_model=List[schemas.RelatorioProduto])
def api_relatorio(db: Session = Depends(get_db)):
    return crud.gerar_relatorio(db)
