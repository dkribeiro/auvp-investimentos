#!/usr/bin/env python3
"""Compara ofertas de renda fixa pela rentabilidade LIQUIDA de IR.

Uso:
  python3 renda_fixa.py --cdi 14.9 --ipca 4.5 \
      --oferta "CDB X|cdb|cdi|110|720" \
      --oferta "LCI Y|lci|cdi|92|720" \
      --oferta "Tesouro IPCA+ 2035|tesouro|ipca|7.1|3300"

Oferta: nome|tipo|indexador|taxa|prazo_dias
  tipo:       cdb lc lci lca cri cra deb deb_incentivada tesouro
  indexador:  cdi  -> taxa = % do CDI (ex.: 110)
              pre  -> taxa = % a.a. (ex.: 14.2)
              ipca -> taxa = spread a.a. sobre IPCA (ex.: 7.1)

Premissas (simplificadas e explicitas no resultado):
- CDI e IPCA constantes no prazo (as projecoes que voce passar).
- IR regressivo sobre o ganho: ate 180d 22,5%; 181-360 20%; 361-720 17,5%; >720 15%.
  Isentos para PF: lci, lca, cri, cra, deb_incentivada.
- Tesouro: taxa de custodia B3 (--custodia, padrao 0,20% a.a.) sobre o saldo.
- Nao considera IOF (so incide em resgates < 30 dias) nem marcacao a mercado.
Confira se a regra de IR vigente mudou antes de confiar no resultado.
"""
import argparse
import sys

ISENTOS = {"lci", "lca", "cri", "cra", "deb_incentivada"}
TIPOS = ISENTOS | {"cdb", "lc", "deb", "tesouro"}


def aliquota_ir(dias):
    if dias <= 180:
        return 0.225
    if dias <= 360:
        return 0.20
    if dias <= 720:
        return 0.175
    return 0.15


def analisar(oferta, cdi, ipca, custodia):
    try:
        nome, tipo, idx, taxa, prazo = [x.strip() for x in oferta.split("|")]
        taxa, prazo = float(taxa.replace(",", ".")), int(prazo)
    except ValueError:
        sys.exit("oferta mal formatada: {!r} (esperado nome|tipo|indexador|taxa|prazo_dias)".format(oferta))
    tipo, idx = tipo.lower(), idx.lower()
    if tipo not in TIPOS:
        sys.exit("tipo invalido: {}".format(tipo))
    if idx == "cdi":
        bruta = cdi * taxa / 100
    elif idx == "pre":
        bruta = taxa / 100
    elif idx == "ipca":
        bruta = (1 + ipca) * (1 + taxa / 100) - 1
    else:
        sys.exit("indexador invalido: {}".format(idx))
    if tipo == "tesouro":
        bruta = (1 + bruta) * (1 - custodia) - 1
    anos = prazo / 365.0
    ganho = (1 + bruta) ** anos - 1
    ir = 0.0 if tipo in ISENTOS else aliquota_ir(prazo)
    ganho_liq = ganho * (1 - ir)
    liquida = (1 + ganho_liq) ** (1 / anos) - 1
    return {
        "nome": nome, "tipo": tipo, "prazo": prazo, "ir": ir,
        "bruta": bruta, "liquida": liquida,
        "pct_cdi_liq": liquida / cdi * 100 if cdi else 0,
        # taxa bruta que um CDB (tributado) no mesmo prazo precisaria para empatar
        "equiv_cdb_bruto": ((1 + ganho_liq / (1 - aliquota_ir(prazo))) ** (1 / anos) - 1),
        "ganho_100k": 100000 * ganho_liq,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--oferta", action="append", required=True)
    ap.add_argument("--cdi", type=float, required=True, help="CDI projetado, %% a.a.")
    ap.add_argument("--ipca", type=float, default=4.5, help="IPCA projetado, %% a.a.")
    ap.add_argument("--custodia", type=float, default=0.20, help="custodia Tesouro, %% a.a.")
    a = ap.parse_args()
    cdi, ipca, cust = a.cdi / 100, a.ipca / 100, a.custodia / 100
    res = sorted((analisar(o, cdi, ipca, cust) for o in a.oferta), key=lambda r: -r["liquida"])
    print("Premissas: CDI {:.2f}% a.a. | IPCA {:.2f}% a.a. | custodia Tesouro {:.2f}% a.a.\n".format(
        a.cdi, a.ipca, a.custodia))
    print("| # | Oferta | Prazo (d) | IR | Bruta a.a. | Liquida a.a. | % CDI liquido | Equiv. CDB bruto | Ganho liq. s/ R$100k |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for i, r in enumerate(res, 1):
        print("| {} | {} | {} | {} | {:.2f}% | {:.2f}% | {:.1f}% | {:.2f}% | R$ {:,.0f} |".format(
            i, r["nome"], r["prazo"], "isento" if r["ir"] == 0 else "{:.1f}%".format(r["ir"] * 100),
            r["bruta"] * 100, r["liquida"] * 100, r["pct_cdi_liq"], r["equiv_cdb_bruto"] * 100,
            r["ganho_100k"]).replace(",", "."))
    print("\n'% CDI liquido' compara com o CDI bruto (referencia de mercado). "
          "'Equiv. CDB bruto' = taxa que um CDB tributado no mesmo prazo precisa render para empatar.")


if __name__ == "__main__":
    main()
