"""Sanitiza respostas da API antes de virarem evidência: segredos, dados pessoais e URLs assinadas.

Uso:
  from sanitizar import limpar
  json.dump(limpar(corpo), arquivo, ensure_ascii=False, indent=2)

Autoteste: python sanitizar.py
"""
import re

# Campos com dados pessoais: o valor vira "<mascarado>". Acrescente os do seu módulo.
PII_KEYS = {"email", "phone", "phone_e164", "avatar_url", "document", "document_formatted", "document_number",
            "cpf", "cnpj", "reference_face", "ip", "x-forwarded-for",
            "last_message", "lastMessage", "summary", "transcript"}
# "name" só é mascarado dentro destes objetos (pessoas); nome de equipe, funil etc. fica.
PERSON_PARENTS = {"contact", "contacts", "attendant", "user", "users", "members", "owner", "created_by",
                  "requested_by", "declined_by"}
SECRET_KEY = re.compile(r"token|password|passwd|secret|api_?key|credential|authorization|cookie", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
SIGNED_URL = re.compile(r"https?://\S*(Signature|GoogleAccessId|X-Goog-|X-Amz-)\S*")


def _vazio(v):
    return v in (None, "", [], {})


def limpar(o, parent=""):
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if SECRET_KEY.search(k) and not _vazio(v):
                out[k] = "<segredo removido>"
            elif k in PII_KEYS and not _vazio(v):
                out[k] = "<mascarado>"
            elif k == "name" and parent in PERSON_PARENTS and v:
                out[k] = "<mascarado>"
            else:
                out[k] = limpar(v, k if isinstance(v, (dict, list)) else parent)
        return out
    if isinstance(o, list):
        return [limpar(i, parent) for i in o]
    if isinstance(o, str):
        return SIGNED_URL.sub("<url assinada>", EMAIL.sub("<email>", o))
    return o


if __name__ == "__main__":
    amostra = {"data": {"team": {"id": 42, "name": "Equipe QA"},
                        "attendant": {"id": 7, "name": "Fulano", "email": "a@b.com",
                                      "avatar_url": "https://x/y.jpg?Signature=abc"},
                        "contact": {"name": "Cliente", "phone": "5511999999999"},
                        "note": "falar com x@y.com em https://s/f.png?X-Goog-Signature=1",
                        "settings": {"api_token": "abc", "voip_password": None}}}
    r = limpar(amostra)["data"]
    assert r["team"]["name"] == "Equipe QA"
    assert r["attendant"] == {"id": 7, "name": "<mascarado>", "email": "<mascarado>", "avatar_url": "<mascarado>"}
    assert r["contact"] == {"name": "<mascarado>", "phone": "<mascarado>"}
    assert r["note"] == "falar com <email> em <url assinada>"
    assert r["settings"] == {"api_token": "<segredo removido>", "voip_password": None}
    print("ok")
