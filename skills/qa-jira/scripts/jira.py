"""Cliente mínimo do Jira Cloud para QA. Escritas são simuladas por padrão: só gravam com --enviar.

Configuração (ambiente ou .env na pasta atual ou acima): JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN.

Uso:
  python jira.py ver CRM-123 [CRM-124 ...]          # card em texto: status, links, subtarefas, transições, descrição, comentários
  python jira.py comentar CRM-123 comentario.md [--enviar]
  python jira.py anexar CRM-123 arq1.json arq2.png [--enviar]   # pula nomes que já estão anexados
  python jira.py horas CRM-123 "1h 30m" "Testes de QA" [--enviar]
  python jira.py autoteste

Em código: from jira import req, adf_texto, md_para_adf
"""
import base64, json, mimetypes, os, re, sys, uuid, urllib.error, urllib.request
from pathlib import Path


def _env(key):
    if os.environ.get(key):
        return os.environ[key]
    for d in [Path.cwd(), *Path.cwd().parents]:
        f = d / ".env"
        if f.is_file():
            m = re.search(rf"(?m)^{re.escape(key)}=([^\r\n]*)", f.read_text(encoding="utf-8-sig"))
            if m:
                return m.group(1).strip().strip('"')
    return ""


def _auth():
    email, token = _env("JIRA_EMAIL"), _env("JIRA_API_TOKEN")
    if not (email and token and _env("JIRA_BASE_URL")):
        sys.exit("Faltam JIRA_BASE_URL, JIRA_EMAIL ou JIRA_API_TOKEN no .env")
    return "Basic " + base64.b64encode(f"{email}:{token}".encode()).decode()


def req(path, method="GET", body=None, raw=None, headers=None):
    """Retorna o JSON da resposta, {} se vazia, ou {"HTTP_ERROR": código, "body": texto} em erro."""
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    h = {"Authorization": _auth(), "Accept": "application/json"}
    if body is not None:
        h["Content-Type"] = "application/json"
    h.update(headers or {})
    r = urllib.request.Request(_env("JIRA_BASE_URL").rstrip("/") + path, method=method, data=data, headers=h)
    try:
        b = urllib.request.urlopen(r, timeout=120).read()
        return json.loads(b) if b else {}
    except urllib.error.HTTPError as e:
        return {"HTTP_ERROR": e.code, "body": e.read().decode(errors="replace")[:2000]}


# ---------- ADF (formato de texto do Jira) ----------

def adf_texto(n):
    """ADF -> texto legível."""
    if isinstance(n, str):
        return n
    if not isinstance(n, dict):
        return ""
    t = n.get("type")
    if t == "text":
        return n.get("text", "")
    if t == "hardBreak":
        return "\n"
    if t == "mention":
        return n.get("attrs", {}).get("text", "@?")
    if t in ("mediaSingle", "media", "mediaGroup", "mediaInline"):
        return "[anexo]"
    if t == "inlineCard":
        return n.get("attrs", {}).get("url", "")
    inner = "".join(adf_texto(c) for c in n.get("content", []))
    if t == "codeBlock":
        return "```\n" + inner + "\n```\n"
    if t == "listItem":
        return "- " + inner
    if t == "heading":
        return "\n## " + inner + "\n"
    if t == "tableRow":
        return "| " + " | ".join(adf_texto(c).strip() for c in n.get("content", [])) + " |\n"
    return inner + ("\n" if t in ("paragraph", "bulletList", "orderedList", "table", "panel") else "")


def _inline(s):
    """**negrito** e `código` -> nós de texto ADF."""
    out = []
    for parte in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", s):
        if not parte:
            continue
        if parte.startswith("**") and parte.endswith("**"):
            out.append({"type": "text", "text": parte[2:-2], "marks": [{"type": "strong"}]})
        elif parte.startswith("`") and parte.endswith("`"):
            out.append({"type": "text", "text": parte[1:-1], "marks": [{"type": "code"}]})
        else:
            out.append({"type": "text", "text": parte})
    return out


def md_para_adf(md):
    """Markdown simples -> ADF: parágrafos (um por linha), listas '- ', blocos ``` e **negrito**/`código`.
    shortcut: sem tabelas, títulos nem imagens; para o documento de evidências monte o ADF direto."""
    blocos, lista, linhas = [], None, md.splitlines()
    i = 0
    while i < len(linhas):
        ln = linhas[i]
        if ln.startswith("```"):
            lang, codigo = ln[3:].strip(), []
            i += 1
            while i < len(linhas) and not linhas[i].startswith("```"):
                codigo.append(linhas[i]); i += 1
            no = {"type": "codeBlock", "content": [{"type": "text", "text": "\n".join(codigo)}]}
            if lang:
                no["attrs"] = {"language": lang}
            blocos.append(no); lista = None
        elif ln.startswith("- "):
            if lista is None:
                lista = {"type": "bulletList", "content": []}; blocos.append(lista)
            lista["content"].append({"type": "listItem", "content": [{"type": "paragraph", "content": _inline(ln[2:])}]})
        elif ln.strip():
            blocos.append({"type": "paragraph", "content": _inline(ln)}); lista = None
        else:
            lista = None
        i += 1
    return {"type": "doc", "version": 1, "content": blocos}


# ---------- comandos ----------

def ver(key):
    i = req(f"/rest/api/3/issue/{key}?expand=transitions,names&fields=*all")
    if "HTTP_ERROR" in i:
        print(key, i); return
    f, names = i["fields"], i.get("names", {})
    print(f"{key} | {f['issuetype']['name']} | {f['status']['name']} | {f['summary']}")
    print("responsável:", (f.get("assignee") or {}).get("displayName"), "| relator:", (f.get("reporter") or {}).get("displayName"))
    for k, v in f.items():  # campos de usuário personalizados (ex.: Tester)
        if k.startswith("customfield_") and isinstance(v, dict) and v.get("accountType"):
            print(f"{names.get(k, k)}:", v.get("displayName"))
    print("pai:", (f.get("parent") or {}).get("key"))
    print("subtarefas:", [(s["key"], s["fields"]["status"]["name"], s["fields"]["summary"]) for s in f.get("subtasks", [])])
    for l in f.get("issuelinks", []):
        if l.get("outwardIssue"):
            print("link:", key, l["type"]["outward"], l["outwardIssue"]["key"])
        else:
            print("link:", key, l["type"]["inward"], l["inwardIssue"]["key"])
    print("anexos:", [(a["filename"], a["created"][:10]) for a in f.get("attachment", [])])
    print("tempo lançado:", (f.get("timetracking") or {}).get("timeSpent"))
    trans = [(t["id"], t["name"], t["to"]["name"]) for t in i.get("transitions", [])]
    print("transições:", trans or "nenhuma (sua conta não pode mover este card)")
    print("\n=== DESCRIÇÃO ===\n" + adf_texto(f.get("description")))
    for k, v in f.items():
        if k.startswith("customfield_") and isinstance(v, dict) and v.get("type") == "doc":
            print(f"\n=== {names.get(k, k)} ===\n" + adf_texto(v))
    print("\n=== COMENTÁRIOS ===")
    for c in (f.get("comment") or {}).get("comments", []):
        print(f"\n--- {c['author']['displayName']} {c['created'][:16]} ---\n" + adf_texto(c["body"]))


def comentar(key, arquivo, enviar):
    texto = Path(arquivo).read_text(encoding="utf-8")
    print(texto)
    if not enviar:
        print("\n[simulação] nada enviado. Use --enviar depois de aprovar o texto."); return
    r = req(f"/rest/api/3/issue/{key}/comment", "POST", {"body": md_para_adf(texto)})
    print(r if "HTTP_ERROR" in r else f"comentário {r['id']} publicado em {key}")


def anexar(key, arquivos, enviar):
    ja = {a["filename"] for a in req(f"/rest/api/3/issue/{key}?fields=attachment")["fields"]["attachment"]}
    for a in map(Path, arquivos):
        if a.name in ja:
            print("já anexado, pulando:", a.name); continue
        if not enviar:
            print("[simulação] anexaria:", a.name); continue
        limite = uuid.uuid4().hex
        tipo = mimetypes.guess_type(a.name)[0] or "application/octet-stream"
        corpo = (f"--{limite}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{a.name}\"\r\n"
                 f"Content-Type: {tipo}\r\n\r\n").encode() + a.read_bytes() + f"\r\n--{limite}--\r\n".encode()
        r = req(f"/rest/api/3/issue/{key}/attachments", "POST", raw=corpo,
                headers={"X-Atlassian-Token": "no-check", "Content-Type": f"multipart/form-data; boundary={limite}"})
        print(r if isinstance(r, dict) and "HTTP_ERROR" in r else f"anexado: {a.name}")


def normalizar_tempo(t):
    return re.sub(r"(\d+[wdhm])(?=\d)", r"\1 ", t.replace(" ", ""))  # "1h30m" dá 400 no Jira; precisa de "1h 30m"


def horas(key, tempo, descricao, enviar):
    tempo = normalizar_tempo(tempo)
    print(f"{key}: {tempo} | {descricao}")
    if not enviar:
        print("[simulação] nada lançado."); return
    r = req(f"/rest/api/3/issue/{key}/worklog", "POST", {"timeSpent": tempo, "comment": md_para_adf(descricao)})
    print(r if "HTTP_ERROR" in r else f"lançado {r.get('timeSpent')} em {key}")


def autoteste():
    d = md_para_adf("Resultado: **OK**\n- item `a`\n- item b\n\n```gherkin\nDado que x\n```\nEvidências: SUB-1")
    tipos = [b["type"] for b in d["content"]]
    assert tipos == ["paragraph", "bulletList", "codeBlock", "paragraph"], tipos
    assert d["content"][0]["content"][1]["marks"] == [{"type": "strong"}]
    assert len(d["content"][1]["content"]) == 2
    assert d["content"][2]["attrs"] == {"language": "gherkin"}
    assert "Dado que x" in adf_texto(d) and "- item a" in adf_texto(d)
    assert normalizar_tempo("1h30m") == "1h 30m" and normalizar_tempo("2h") == "2h"
    print("ok")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--enviar"]
    enviar = "--enviar" in sys.argv
    if not a or a[0] not in ("ver", "comentar", "anexar", "horas", "autoteste"):
        sys.exit(__doc__)
    if a[0] == "ver":
        for k in a[1:]:
            ver(k); print("\n" + "=" * 70)
    elif a[0] == "comentar":
        comentar(a[1], a[2], enviar)
    elif a[0] == "anexar":
        anexar(a[1], a[2:], enviar)
    elif a[0] == "horas":
        horas(a[1], a[2], a[3], enviar)
    else:
        autoteste()
