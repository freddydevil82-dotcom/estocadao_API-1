from fastapi import Request
from fastapi.responses import RedirectResponse

# Login simples apenas para estudo.
# Depois você pode trocar por tabela de usuários no banco.
USUARIO_PADRAO = "admin"
SENHA_PADRAO = "admin123"
COOKIE_LOGIN = "estoque_logado"


def conferir_login(usuario: str, senha: str) -> bool:
    return usuario == USUARIO_PADRAO and senha == SENHA_PADRAO


def usuario_logado(request: Request) -> bool:
    return request.cookies.get(COOKIE_LOGIN) == "sim"


def redirecionar_login():
    return RedirectResponse(url="/login", status_code=303)
