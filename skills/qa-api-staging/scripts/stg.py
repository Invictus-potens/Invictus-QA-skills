"""Chamadas à API de staging com cookie de sessão + CSRF.

Configuração no .env (procurado na pasta atual e nas de cima):
  API_BASE_URL=https://api.staging...
  SESSION_ADMIN=<valor do cookie __Host-atendas_session>
  SESSION_<PAPEL>=...

Uso:
  import stg
  status, corpo = stg.call("GET", "/iam/me", quem="ADMIN")
"""
import json, os, re, urllib.error, urllib.request
from pathlib import Path

SESSION_COOKIE = "__Host-atendas_session"
CSRF_COOKIE = "__Host-atendas_csrf"
CSRF_PATH = "/iam/auth/csrf"


def _env_file():
    for d in [Path.cwd(), *Path.cwd().parents]:
        if (d / ".env").is_file():
            return d / ".env"
    return None


def env(key, default=""):
    """Lê do ambiente e, se faltar, do .env. Relido a cada chamada: um cookie novo vale sem reiniciar."""
    if os.environ.get(key):
        return os.environ[key]
    f = _env_file()
    if f:
        m = re.search(rf"(?m)^{re.escape(key)}=([^\r\n]*)", f.read_text(encoding="utf-8-sig"))
        if m:
            return m.group(1).strip().strip('"')
    return default


def session(quem):
    v = env(f"SESSION_{quem.upper()}")
    if not v:
        raise SystemExit(f"SESSION_{quem.upper()} vazio no .env: copie o cookie {SESSION_COOKIE} do navegador")
    return v


_csrf = {}
last_headers = {}


def call(method, path, body=None, quem="ADMIN", headers=None, extra_cookies=""):
    """Retorna (status, corpo). corpo é dict/list, None (resposta vazia) ou texto (resposta não JSON)."""
    global last_headers
    base = env("API_BASE_URL").rstrip("/")
    if not base:
        raise SystemExit("API_BASE_URL vazio no .env")
    cookie = f"{SESSION_COOKIE}={session(quem)}" + (f"; {extra_cookies}" if extra_cookies else "")
    h = {"Accept": "application/json", "Cookie": cookie}
    if body is not None:
        h["Content-Type"] = "application/json"  # só com corpo: GET/DELETE com esse cabeçalho e sem corpo pode dar 400
    if method.upper() not in ("GET", "HEAD"):
        if quem not in _csrf:
            s, b = call("GET", CSRF_PATH, quem=quem, extra_cookies=extra_cookies)
            if s != 200 or not isinstance(b, dict) or "csrf_token" not in b:
                raise SystemExit(f"Não consegui o CSRF (HTTP {s}): a sessão de {quem} provavelmente caiu")
            _csrf[quem] = b["csrf_token"]
        h["X-CSRF-TOKEN"] = _csrf[quem]
        h["Cookie"] += f"; {CSRF_COOKIE}={_csrf[quem]}"
    h.update(headers or {})
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(base + path, method=method.upper(), headers=h, data=data)
    try:
        x = urllib.request.urlopen(r, timeout=60)
        raw, code, last_headers = x.read(), x.status, dict(x.headers)
    except urllib.error.HTTPError as e:
        raw, code, last_headers = e.read(), e.code, dict(e.headers)
    if not raw:
        return code, None
    try:
        return code, json.loads(raw)
    except ValueError:
        return code, raw.decode(errors="replace")[:800]


if __name__ == "__main__":
    s, b = call("GET", "/iam/me")
    d = (b or {}).get("data", {}) if isinstance(b, dict) else {}
    # imprime só o essencial: /iam/me pode trazer e-mails e configurações sensíveis
    print("HTTP", s, "| usuário", d.get("id"), "| empresa", (d.get("company") or {}).get("id"))
