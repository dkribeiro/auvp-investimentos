#!/usr/bin/env python3
"""Status da carteira e distribuicao de aporte pelo Diagrama do Cerrado (AUVP).

Uso:
  python3 carteira.py status [--dir carteira]
  python3 carteira.py aporte <valor> [--dir carteira] [--min 200] [--modo oficial|proporcional]

Regra OFICIAL da AUVP (padrao; FAQ do Diagrama do Cerrado, "Como realizar o seu aporte"):
  1. identifica a classe com maior "vacuo" entre % meta e % atual;
  2. dentro dela, sugere o ativo de MAIOR NOTA (nota > 0 e quantidade > 0;
     ativos com quantidade 0 nunca recebem indicacao). Empate de nota: o que
     esta mais abaixo do seu ideal (nota / soma das notas da classe).
  Para aportes grandes o script aplica a regra em cascata: o ativo escolhido
  recebe ate a classe atingir a meta, recalcula e repete com o restante.
  Uma classe com meta mas sem ativo elegivel e pulada (na AUVP ela "trava" o diagrama).
Modo proporcional (antigo): aporte dividido entre classes e ativos
  proporcionalmente aos deficits; compras abaixo de --min sao descartadas.
Nunca sugere venda: rebalanceamento e feito pelo aporte.
"""
import argparse
import csv
import json
import os
import sys
from collections import OrderedDict

CLASSES = OrderedDict([
    ("renda_fixa", "Renda Fixa"),
    ("acoes_br", "Acoes Nacionais"),
    ("acoes_exterior", "Acoes Internacionais"),
    ("fiis", "Fundos Imobiliarios"),
    ("reits", "REITs"),
    ("cripto", "Criptomoedas"),
    ("renda_fixa_exterior", "Renda Fixa Internacional"),
    ("outros", "Outros (multimercado, infra etc.)"),
])


# ativos que o usuário decidiu manter sem aporte e sem venda (config.json -> manter_sem_aporte)
MANTER = {}


def brl(v):
    s = "{:,.2f}".format(v)
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v):
    return "{:.2f}%".format(v * 100)


def load(data_dir):
    with open(os.path.join(data_dir, "config.json"), encoding="utf-8") as f:
        config = json.load(f)
    MANTER.update(config.get("manter_sem_aporte", {}))
    metas = {k: float(v) / 100 for k, v in config["metas_pct"].items()}
    soma = sum(metas.values())
    if abs(soma - 1) > 1e-6:
        sys.exit("metas_pct soma {:.1f}%, deveria ser 100%".format(soma * 100))
    posicoes = []
    with open(os.path.join(data_dir, "posicoes.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["classe"] not in CLASSES:
                sys.exit("classe invalida em posicoes.csv: {} ({})".format(row["classe"], row["ativo"]))
            posicoes.append({
                "ativo": row["ativo"],
                "classe": row["classe"],
                "quantidade": float(row["quantidade"] or 0),
                "valor": float(row["valor_atual_brl"] or 0),
                "nota": int(float(row["nota"] or 0)),
                "atualizado_em": row.get("atualizado_em") or "",
            })
    return metas, posicoes


def ideais(metas, posicoes, patrimonio_alvo):
    """Valor ideal de cada ativo; ativos com nota <= 0 tem ideal 0."""
    out = {}
    for classe in CLASSES:
        aprovados = [p for p in posicoes if p["classe"] == classe and p["nota"] > 0]
        soma_notas = sum(p["nota"] for p in aprovados)
        for p in aprovados:
            out[p["ativo"]] = patrimonio_alvo * metas.get(classe, 0) * p["nota"] / soma_notas
    return out


def tabela_classes(metas, posicoes, patrimonio, compras=None):
    compras = compras or {}
    linhas = ["| Classe | Atual | % atual | Meta | Desvio | Aporte |", "|---|---:|---:|---:|---:|---:|"]
    for classe, nome in CLASSES.items():
        valor = sum(p["valor"] for p in posicoes if p["classe"] == classe)
        atual = valor / patrimonio if patrimonio else 0
        meta = metas.get(classe, 0)
        aporte = sum(v for a, v in compras.items() if classe_de(posicoes, a) == classe)
        linhas.append("| {} | {} | {} | {} | {:+.2f} p.p. | {} |".format(
            nome, brl(valor), pct(atual), pct(meta), (atual - meta) * 100, brl(aporte) if aporte else "-"))
    return "\n".join(linhas)


def classe_de(posicoes, ativo):
    for p in posicoes:
        if p["ativo"] == ativo:
            return p["classe"]
    return None


def avisos(metas, posicoes):
    msgs = []
    for classe, nome in CLASSES.items():
        if metas.get(classe, 0) > 0 and not any(p["classe"] == classe and p["nota"] > 0 for p in posicoes):
            msgs.append("Classe **{}** tem meta {} mas nenhum ativo com nota > 0: o aporte dela fica sem destino. "
                        "Analise candidatos no checklist.".format(nome, pct(metas[classe])))
    for classe, nome in CLASSES.items():
        valor = sum(p["valor"] for p in posicoes if p["classe"] == classe
                    and p["ativo"] not in MANTER)
        if metas.get(classe, 0) == 0 and valor > 0:
            msgs.append("Classe **{}** tem meta 0% mas {} investidos: nao recebe aporte. "
                        "Decidir se mantem, vende ou ajusta a meta.".format(nome, brl(valor)))
    fora = [p for p in posicoes if p["nota"] <= 0 and p["valor"] > 0]
    for p in fora:
        msgs.append("{} tem nota {} e {} investidos: fora do diagrama (nao recebe aporte). Reavaliar tese.".format(
            p["ativo"], p["nota"], brl(p["valor"])))
    datas = sorted(p["atualizado_em"] for p in posicoes if p["valor"] > 0 and p["atualizado_em"])
    sem_data = [p["ativo"] for p in posicoes if p["valor"] > 0 and not p["atualizado_em"]]
    if datas:
        msgs.append("Cotacao mais antiga: {}.".format(datas[0]))
    if sem_data:
        msgs.append("Sem data de atualizacao: {}.".format(", ".join(sem_data)))
    return msgs


def distribuir(aporte, deficits, minimo):
    """Distribui proporcional ao deficit, descartando compras < minimo."""
    ativos = {a: d for a, d in deficits.items() if d > 0}
    while ativos:
        total_def = sum(ativos.values())
        if total_def <= aporte:
            compras = dict(ativos)  # cobre todos os deficits
        else:
            compras = {a: aporte * d / total_def for a, d in ativos.items()}
        pequenos = [a for a, v in compras.items() if v < minimo]
        if not pequenos or len(pequenos) == len(compras):
            return compras
        menor = min(pequenos, key=lambda a: compras[a])
        del ativos[menor]
    return {}


def cmd_status(metas, posicoes):
    patrimonio = sum(p["valor"] for p in posicoes)
    print("# Status da carteira\n")
    print("Patrimonio: **{}**\n".format(brl(patrimonio)))
    print(tabela_classes(metas, posicoes, patrimonio))
    ideal = ideais(metas, posicoes, patrimonio)
    print("\n## Ativos vs. ideal do diagrama\n")
    print("| Ativo | Classe | Nota | Atual | Ideal | Falta |")
    print("|---|---|---:|---:|---:|---:|")
    for p in sorted(posicoes, key=lambda p: (list(CLASSES).index(p["classe"]), -p["nota"])):
        i = ideal.get(p["ativo"], 0)
        print("| {} | {} | {} | {} | {} | {} |".format(
            p["ativo"], CLASSES[p["classe"]], p["nota"], brl(p["valor"]), brl(i), brl(max(i - p["valor"], 0))))
    for m in avisos(metas, posicoes):
        print("- " + m)


def elegiveis(posicoes, classe):
    """Regra AUVP: so ativos com nota > 0 e quantidade > 0 recebem aporte."""
    return [p for p in posicoes if p["classe"] == classe and p["nota"] > 0 and p["quantidade"] > 0]


def aporte_oficial(metas, posicoes, aporte):
    """Cascata da regra oficial: classe com maior vacuo -> ativo de maior nota."""
    valor = {p["ativo"]: p["valor"] for p in posicoes}
    restante, compras, passos = aporte, {}, []
    classes = [c for c in CLASSES if metas.get(c, 0) > 0 and elegiveis(posicoes, c)]
    while restante > 0.01:
        total = sum(valor.values()) + restante
        atual = {c: sum(valor[p["ativo"]] for p in posicoes if p["classe"] == c) for c in classes}
        vacuo = {c: metas[c] - atual[c] / (total - restante) for c in classes}
        abertas = [c for c in classes if total * metas[c] - atual[c] > 0.01]
        if not abertas:
            break
        classe = max(abertas, key=lambda c: vacuo[c])
        cands = elegiveis(posicoes, classe)
        soma = sum(p["nota"] for p in cands)
        alvo = max(cands, key=lambda p: (p["nota"],
                   total * metas[classe] * p["nota"] / soma - valor[p["ativo"]]))
        v = min(restante, total * metas[classe] - atual[classe])
        compras[alvo["ativo"]] = compras.get(alvo["ativo"], 0) + v
        valor[alvo["ativo"]] += v
        restante -= v
        passos.append((classe, vacuo[classe], alvo["ativo"], alvo["nota"], v))
    return compras, passos


def cmd_aporte(metas, posicoes, aporte, minimo, modo="oficial"):
    patrimonio = sum(p["valor"] for p in posicoes)
    alvo = patrimonio + aporte
    passos = []
    if modo == "oficial":
        compras, passos = aporte_oficial(metas, posicoes, aporte)
    else:
        compras = aporte_proporcional(metas, posicoes, aporte, alvo, minimo)
    imprimir_aporte(metas, posicoes, aporte, patrimonio, alvo, compras, passos, modo)


def aporte_proporcional(metas, posicoes, aporte, alvo, minimo):
    ideal = ideais(metas, posicoes, alvo)
    valor = {p["ativo"]: p["valor"] for p in posicoes}
    # 1) classe: so recebe se estiver abaixo da meta e tiver ativo aprovado
    deficit_classe = {}
    for classe in CLASSES:
        if not any(p["classe"] == classe and p["nota"] > 0 for p in posicoes):
            continue
        atual = sum(p["valor"] for p in posicoes if p["classe"] == classe)
        deficit_classe[classe] = alvo * metas.get(classe, 0) - atual
    por_classe = distribuir(aporte, deficit_classe, 0)
    # 2) dentro da classe: proporcional ao deficit de cada ativo
    compras = {}
    for classe, verba in por_classe.items():
        defs = {a: i - valor[a] for a, i in ideal.items() if classe_de(posicoes, a) == classe}
        compras.update(distribuir(verba, defs, minimo))
    return compras


def imprimir_aporte(metas, posicoes, aporte, patrimonio, alvo, compras, passos, modo):
    usado = sum(compras.values())
    print("# Aporte de {} (regra {})\n".format(brl(aporte), modo))
    print("Patrimonio antes: {} | depois: {}\n".format(brl(patrimonio), brl(alvo)))
    print(tabela_classes(metas, posicoes, patrimonio, compras))
    if passos:
        print("\n## Passos da regra oficial\n")
        print("| # | Classe com maior vacuo | Vacuo | Ativo (maior nota) | Nota | Valor |")
        print("|---:|---|---:|---|---:|---:|")
        for i, (c, vac, a, n, v) in enumerate(passos, 1):
            print("| {} | {} | {:+.2f} p.p. | {} | {} | {} |".format(i, CLASSES[c], vac * 100, a, n, brl(v)))
    print("\n## Compras sugeridas pelo diagrama\n")
    print("| Ativo | Classe | Nota | Comprar | Qtd estimada |")
    print("|---|---|---:|---:|---:|")
    por_ativo = {p["ativo"]: p for p in posicoes}
    for a, v in sorted(compras.items(), key=lambda kv: -kv[1]):
        p = por_ativo[a]
        if p["quantidade"] > 0 and p["valor"] > 0 and p["classe"] != "renda_fixa":
            qtd = "{:.4g}".format(v / (p["valor"] / p["quantidade"]))
        else:
            qtd = "cotar"
        print("| {} | {} | {} | {} | {} |".format(a, CLASSES[p["classe"]], p["nota"], brl(v), qtd))
    sobra = aporte - usado
    if sobra > 0.01:
        print("\nSobra nao alocada: **{}** (todos os deficits cobertos ou classes sem ativos aprovados).".format(brl(sobra)))
    print("\n## Avisos\n")
    for m in avisos(metas, posicoes):
        print("- " + m)
    if modo == "oficial":
        ideal = ideais(metas, posicoes, alvo)
        por_ativo = {p["ativo"]: p for p in posicoes}
        for a in compras:
            if por_ativo[a]["valor"] >= ideal.get(a, 0):
                print("- **{}** ja esta acima do proprio ideal ({} vs {}): a regra oficial escolhe pela nota, nao pelo ideal, "
                      "porque os outros ativos da classe estao com quantidade 0 ou nota menor. Risco de concentracao: "
                      "considere comprar a 1a cota dos ativos aprovados com quantidade 0.".format(
                          a, brl(por_ativo[a]["valor"]), brl(ideal.get(a, 0))))
        for classe, nome in CLASSES.items():
            vigia = [p["ativo"] for p in posicoes if p["classe"] == classe and p["nota"] > 0 and p["quantidade"] <= 0]
            if metas.get(classe, 0) > 0 and vigia and not elegiveis(posicoes, classe):
                print("- Classe **{}**: {} tem nota > 0 mas quantidade 0. Pela regra da AUVP, ativo com quantidade 0 "
                      "nunca recebe aporte; a classe so entra no diagrama depois da 1a cota comprada.".format(nome, ", ".join(vigia)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comando", choices=["status", "aporte"])
    ap.add_argument("valor", nargs="?", type=float)
    ap.add_argument("--dir", default="carteira")
    ap.add_argument("--min", type=float, default=200.0, help="compra minima por ativo em R$ no modo proporcional (padrao 200)")
    ap.add_argument("--modo", choices=["oficial", "proporcional"], default="oficial")
    ap.add_argument("--resgate", action="append", default=[], metavar="ATIVO",
                    help="titulo/ativo que venceu ou foi vendido: sai da carteira antes do calculo (repita para varios); "
                         "sem <valor>, o aporte e a soma deles")
    args = ap.parse_args()
    metas, posicoes = load(args.dir)
    if args.resgate:
        nomes = {p["ativo"] for p in posicoes}
        faltando = [r for r in args.resgate if r not in nomes]
        if faltando:
            sys.exit("--resgate: {} nao esta em posicoes.csv. Ativos parecidos: {}".format(
                ", ".join(faltando), ", ".join(n for n in nomes if any(f.split()[0].lower() in n.lower() for f in faltando)) or "-"))
        resgatado = sum(p["valor"] for p in posicoes if p["ativo"] in args.resgate)
        posicoes = [p for p in posicoes if p["ativo"] not in args.resgate]
        print("Resgate de {}: {} sai da carteira.\n".format(", ".join(args.resgate), brl(resgatado)))
        if args.comando == "aporte" and not args.valor:
            args.valor = resgatado
    if args.comando == "status":
        cmd_status(metas, posicoes)
    else:
        if not args.valor or args.valor <= 0:
            sys.exit("informe o valor do aporte")
        cmd_aporte(metas, posicoes, args.valor, args.min, args.modo)


if __name__ == "__main__":
    main()
