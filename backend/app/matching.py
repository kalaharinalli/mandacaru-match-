"""Algoritmo de compatibilidade (score de 0 a 100).

Pesos:
- Setor de atuação ........... 40
- Estágio da startup ......... 25
- Ticket de investimento ..... 15 (mentores ganham os 15 pontos, pois não investem)
- Tags em comum .............. até 10 (5 por tag)
- Localização ................ 10 mesma cidade / 6 ambos no Nordeste
"""
from .models import Apoiador, Startup

CIDADES_NE = {
    "recife", "olinda", "jaboatão dos guararapes", "caruaru", "petrolina", "fortaleza", "joão pessoa",
    "campina grande", "salvador", "natal", "maceió", "aracaju", "teresina", "são luís", "feira de santana",
}


def _fmt(v: int) -> str:
    return f"R$ {v / 1000:g} mi".replace(".", ",") if v >= 1000 else f"R$ {v} mil"


def calcula_score(s: Startup, a: Apoiador, tipo: str) -> tuple[int, list[str]]:
    pontos, motivos = 0, []
    if s.setor in a.setores:
        pontos += 40
        motivos.append(f"atua em {s.setor}")
    if s.estagio in a.estagios:
        pontos += 25
        motivos.append(f"apoia o estágio {s.estagio}")
    if tipo == "mentor":
        pontos += 15
        motivos.append("mentoria sem ticket de investimento")
    elif a.ticket_min <= s.ticket <= a.ticket_max:
        pontos += 15
        motivos.append(f"ticket entre {_fmt(a.ticket_min)} e {_fmt(a.ticket_max)}")
    elif a.ticket_min * 0.7 <= s.ticket <= a.ticket_max * 1.3:
        pontos += 7
        motivos.append("ticket próximo da faixa")
    comuns = sorted({t.lower() for t in s.tags} & {t.lower() for t in a.tags})
    if comuns:
        pontos += min(len(comuns) * 5, 10)
        motivos.append("interesses em comum: " + ", ".join(comuns))
    cs, ca = s.cidade.strip().lower(), a.cidade.strip().lower()
    if cs == ca:
        pontos += 10
        motivos.append(f"mesma cidade ({s.cidade})")
    elif cs in CIDADES_NE and ca in CIDADES_NE:
        pontos += 6
        motivos.append("ambos no Nordeste")
    return min(pontos, 100), motivos
