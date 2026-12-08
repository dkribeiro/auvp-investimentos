#!/usr/bin/env python3
"""Calculadoras com as mesmas formulas das ferramentas AUVP (refeitas localmente, sem gravar nada no site).

Uso:
  python3 calculadoras.py graham --lpa 2.14 --vpa 32.47 [--preco 22.10]
  python3 calculadoras.py bazin --dpa 1.2 1.1 1.3 1.0 1.25 [--dy 6] [--preco 40]
  python3 calculadoras.py gordon --lpa 1.49 --payout 65.35 [--g 5] [--ke 13.75] [--preco 50]
  python3 calculadoras.py todos --lpa 2.14 --vpa 32.47 --payout 40 --dpa 1.2 1.1 1.3 1.0 1.25 --preco 22.10
  python3 calculadoras.py milhao --taxa 10 --inicial 10000 --desejado 1000000 [--aportes 500 1000 2000]

Formulas (Analitica -> Calculadora de Preco Justo, conferidas a mao em 12/2026):
- Graham: sqrt(22,5 x LPA x VPA). Nao serve para empresas com prejuizo, tech ou "esticadas" (P/L e P/VP altos).
- Bazin:  media dos dividendos por acao dos ultimos 5 anos / DY minimo (padrao 6%).
- Gordon: D1 / (Ke - g), D1 = LPA x payout x (1 + g). Padroes AUVP: g = 5%, Ke = Selic (13,75%).
Primeiro Milhao (Ferramentas AUVP): juros compostos mensais, taxa mensal = (1 + a)^(1/12) - 1,
aporte mensal no fim de cada mes, horizontes 10..40 anos.
"""
import argparse
import math

APORTES_PADRAO = [50, 100, 200, 300, 400, 500, 1000, 2000, 3000, 5000, 10000, 15000, 20000, 30000, 50000]
ANOS = [10, 15, 20, 25, 30, 35, 40]


def brl(v):
    return "R$ " + "{:,.2f}".format(v).replace(",", "X").replace(".", ",").replace("X", ".")


def graham(lpa, vpa):
    if lpa <= 0 or vpa <= 0:
        return None
    return math.sqrt(22.5 * lpa * vpa)


def bazin(dpas, dy):
    return (sum(dpas) / len(dpas)) / (dy / 100)


def gordon(lpa, payout, g, ke):
    if ke <= g:
        return None
    d1 = lpa * payout / 100 * (1 + g / 100)
    return d1 / ((ke - g) / 100)


def linha(nome, justo, preco):
    if justo is None:
        return "| {} | nao aplicavel | - |".format(nome)
    up = "{:+.1f}%".format((justo / preco - 1) * 100) if preco else "-"
    return "| {} | {} | {} |".format(nome, brl(justo), up)


def montante(taxa_anual, inicial, aporte, anos):
    i = (1 + taxa_anual / 100) ** (1 / 12) - 1
    n = anos * 12
    if i == 0:
        return inicial + aporte * n
    return inicial * (1 + i) ** n + aporte * ((1 + i) ** n - 1) / i


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("calc", choices=["graham", "bazin", "gordon", "todos", "milhao"])
    ap.add_argument("--lpa", type=float)
    ap.add_argument("--vpa", type=float)
    ap.add_argument("--dpa", type=float, nargs="+", help="dividendos por acao dos ultimos anos")
    ap.add_argument("--dy", type=float, default=6.0, help="DY minimo desejado %% (Bazin)")
    ap.add_argument("--payout", type=float, help="payout %%")
    ap.add_argument("--g", type=float, default=5.0, help="crescimento %% (Gordon)")
    ap.add_argument("--ke", type=float, default=13.75, help="custo de capital %% (Gordon; padrao = Selic)")
    ap.add_argument("--preco", type=float, help="cotacao atual, para o upside")
    ap.add_argument("--taxa", type=float, help="rendimento anual %% (Primeiro Milhao)")
    ap.add_argument("--inicial", type=float, default=0.0)
    ap.add_argument("--desejado", type=float, default=1_000_000.0)
    ap.add_argument("--aportes", type=float, nargs="+", default=APORTES_PADRAO)
    a = ap.parse_args()

    if a.calc == "milhao":
        if a.taxa is None:
            ap.error("informe --taxa")
        print("Rendimento {:.2f}% a.a. ({:.4f}% a.m.), inicial {}, alvo {} (* = atingiu)\n".format(
            a.taxa, ((1 + a.taxa / 100) ** (1 / 12) - 1) * 100, brl(a.inicial), brl(a.desejado)))
        print("| Aporte/mes | " + " | ".join("{} anos".format(n) for n in ANOS) + " |")
        print("|---:|" + "---:|" * len(ANOS))
        for ap_m in a.aportes:
            cels = []
            for n in ANOS:
                v = montante(a.taxa, a.inicial, ap_m, n)
                cels.append(brl(v) + (" *" if v >= a.desejado else ""))
            print("| {} | {} |".format(brl(ap_m), " | ".join(cels)))
        return

    print("| Metodo | Preco justo | Upside vs cotacao |")
    print("|---|---:|---:|")
    if a.calc in ("graham", "todos") and a.lpa is not None and a.vpa is not None:
        print(linha("Graham", graham(a.lpa, a.vpa), a.preco))
    if a.calc in ("bazin", "todos") and a.dpa:
        print(linha("Bazin (DY {}%)".format(a.dy), bazin(a.dpa, a.dy), a.preco))
    if a.calc in ("gordon", "todos") and a.lpa is not None and a.payout is not None:
        print(linha("Gordon (g {}%, Ke {}%)".format(a.g, a.ke), gordon(a.lpa, a.payout, a.g, a.ke), a.preco))


if __name__ == "__main__":
    main()
