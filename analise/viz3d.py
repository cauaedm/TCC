"""Visualizador 3D da "cidade das firmas" (Rerun), ao vivo ou gravado em .rrd.

A simulação é reexecutada com a mesma semente e configuração dos experimentos. O observer não
consome números aleatórios, então a trajetória vista é a mesma que gerou os números do CSV.

Mapa visual (tudo que é invisível no modelo vira forma, cor ou movimento):
  firma               prédio: largura ~ sqrt(nº de agentes), altura ~ log(1 + produção)
  estado da firma     azul = sem VC | verde = investida | vermelho = comuns valem zero (overhang)
                      | laranja = investida e sem caixa (demitindo)
  caixa da startup    placa dourada no topo, espessura ~ meses de caixa restantes
  agente              partícula em órbita da firma: cor = theta (preferência por renda),
                      altitude = esforço, velocidade angular = renda por membro da firma
  troca de firma      arco de migração, da firma antiga para a nova
  aporte              feixe do "fundo" flutuante até a firma: dourado = seed, verde = follow-on,
                      laranja = down round; espessura ~ sqrt(cheque)
  liquidez global     densidade da chuva dourada (orçamento dos fundos no mês)
  Selic               cor do chão: azul (juro baixo) a vermelho (juro alto)
  IPO / M&A / morte   feixe ciano para cima / feixe magenta / cratera vermelha

Uso:
  python -m analise.viz3d                                  # cenário real, abre o visualizador ao vivo
  python -m analise.viz3d --compare real selic_const       # cenários lado a lado, mesma semente
  python -m analise.viz3d --set antidilution=ratchet L=2   # qualquer parâmetro de axtell_vc.BASE
  python -m analise.viz3d --save cidade.rrd                # grava em arquivo (abrir com: rerun cidade.rrd)
"""
import argparse
import ast
import os
import shutil
import sysconfig
from datetime import datetime

import numpy as np
import rerun as rr
import rerun.blueprint as rrb

from modelo.axtell_vc import BASE, simulate_vc, waterfall

GOLDEN = np.pi * (3 - np.sqrt(5))
SPACING = 1.7
FUND_Z = 34.0
COLORS = dict(boot=(92, 132, 178), backed=(46, 204, 128), overhang=(232, 52, 64), starving=(255, 150, 40),
              seed=(255, 205, 60), follow=(170, 230, 90), down=(255, 120, 30), ipo=(80, 230, 255),
              ma=(235, 80, 235), death=(200, 30, 40), rain=(255, 215, 90))

LEGEND = """# Cidade das firmas: legenda

| Elemento | Significa |
|---|---|
| Prédio | firma (largura = nº de agentes, altura = produção) |
| Azul / verde / vermelho / laranja | sem VC / investida / comuns valem zero / investida sem caixa |
| Placa dourada no topo | meses de caixa restantes |
| Partícula | agente: cor = θ (roxo = prefere lazer, amarelo = prefere renda), altura = esforço |
| Velocidade da órbita | renda por membro da firma |
| Arco fino | agente trocando de firma |
| Feixe do fundo | aporte: dourado = seed, verde = follow-on, laranja = down round |
| Chuva dourada | liquidez dos fundos no mês |
| Cor do chão | Selic: azul = baixa, vermelho = alta |
| Feixe ciano / magenta | IPO / M&A |
| Cratera vermelha | firma investida que morreu |
"""


def plasma(x):
    """Rampa roxo -> laranja -> amarelo para theta em [0, 1]."""
    stops = np.array([[13, 8, 135], [126, 3, 168], [204, 71, 120], [248, 149, 64], [240, 249, 33]], float)
    x = np.clip(np.asarray(x, float), 0, 1) * (len(stops) - 1)
    i = np.minimum(x.astype(int), len(stops) - 2)
    w = (x - i)[:, None]
    return ((1 - w) * stops[i] + w * stops[i + 1]).astype(np.uint8)


def arc(p0, p1, lift, n=16):
    """Parábola 3D de p0 a p1 com altura extra 'lift' no meio."""
    s = np.linspace(0, 1, n)[:, None]
    pts = (1 - s) * p0 + s * p1
    pts[:, 2] += lift * 4 * s[:, 0] * (1 - s[:, 0])
    return pts


class CityObserver:
    """Recebe o estado mensal de simulate_vc e o desenha sob o prefixo dado (um cenário)."""

    def __init__(self, prefix, start=-24, every=1):
        self.prefix, self.start, self.every = prefix, start, every
        self.slot_of, self.free, self.next_slot = {}, [], 0
        self.pos = {}      # firma -> posição do centro no chão (persistente após a morte)
        self.phase = None  # fase orbital acumulada de cada agente

    def slot_pos(self, g):
        if g not in self.slot_of:
            k = self.free.pop() if self.free else self.next_slot
            self.next_slot += k == self.next_slot
            self.slot_of[g] = k
            r = SPACING * np.sqrt(k + 0.5) * 1.6
            self.pos[g] = np.array([r * np.cos(k * GOLDEN), r * np.sin(k * GOLDEN), 0.0])
        return self.pos[g]

    def release(self, g):
        if g in self.slot_of:
            self.free.append(self.slot_of.pop(g))
            self.free.sort(reverse=True)

    def __call__(self, st):
        t = st["t"]
        for g, _ in st["ev"]["deaths"]:  # firmas mortas liberam o terreno mesmo fora da janela
            if t < self.start:
                self.release(g)
        if t < self.start or t % self.every:
            return
        P = self.prefix
        y, mo = divmod(t, 12)
        rr.set_time("mes", sequence=t)
        rr.set_time("data", timestamp=datetime(2019 + y, mo + 1, 1))
        members, O, vc, m = st["members"], st["O"], st["vc"], st["m"]
        theta, effort, firm_of = st["theta"], st["effort"], st["firm_of"]
        if self.phase is None:
            self.phase = np.random.default_rng(0).uniform(0, 2 * np.pi, len(theta))

        firms = sorted(members, key=lambda g: self.slot_of.get(g, 10**9))
        centers, halves, colors, labels, tops, cash_boxes, cash_half = [], [], [], [], {}, [], []
        income = {}
        for g in firms:
            n, out = len(members[g]), O[g]
            c = self.slot_pos(g)
            w, h = 0.33 * np.sqrt(n), 0.35 + 1.5 * np.log1p(out)
            d = vc.get(g)
            if d:
                V = m * out + d["cash"]
                _, com = waterfall(V, d["P"], d["phi"], st["participating"])
                state = "starving" if d["cash"] <= 0 else ("overhang" if com <= 1e-9 else "backed")
                if d["burn"] > 0:
                    months_left = d["cash"] / d["burn"]
                    th = 0.12 + 0.05 * months_left
                    cash_boxes.append(c + [0, 0, h + th / 2])
                    cash_half.append([w * 0.92, w * 0.92, th / 2])
                income[g] = (out + d["burn"]) / n
                lab = f"firma {g}: {n} agentes, produção {out:.0f}, V {V:.0f}, comuns {com:.0f}, caixa {d['cash']:.0f}"
            else:
                state = "boot"
                income[g] = out / n
                lab = f"firma {g}: {n} agentes, produção {out:.0f}"
            centers.append(c + [0, 0, h / 2])
            halves.append([w, w, h / 2])
            colors.append(COLORS[state])
            labels.append(lab)
            tops[g] = (c, w, h)
        rr.log(f"{P}/cidade/firmas", rr.Boxes3D(centers=centers, half_sizes=halves, colors=colors,
                                                labels=labels, show_labels=False, fill_mode="solid"))
        rr.log(f"{P}/cidade/caixa", rr.Boxes3D(centers=cash_boxes, half_sizes=cash_half,
                                               colors=[(255, 215, 90, 210)] * len(cash_boxes), fill_mode="solid"))

        # agentes em órbita: altitude = esforço, cor = theta, velocidade = renda por membro
        A = len(theta)
        pos = np.zeros((A, 3))
        for g in firms:
            c, w, h = tops[g]
            ids = np.fromiter(members[g], int)
            self.phase[ids] += 0.15 + 0.6 * np.tanh(income[g] / 3)
            ang = self.phase[ids]
            rad = w + 0.35 + 0.08 * np.arange(len(ids)) % 0.5
            pos[ids, 0] = c[0] + rad * np.cos(ang)
            pos[ids, 1] = c[1] + rad * np.sin(ang)
            pos[ids, 2] = 0.2 + effort[ids] * (h + 0.6)
        rr.log(f"{P}/cidade/agentes", rr.Points3D(pos, colors=plasma(theta), radii=0.05 + 0.1 * effort))

        ev = st["ev"]
        mig = [arc(self.pos.get(a, tops.get(a, (np.zeros(3),))[0]) + [0, 0, 0.4],
                   self.slot_pos(b) + [0, 0, 0.4], 2.5) for _, a, b in ev["moves"] if b in members]
        rr.log(f"{P}/cidade/migracoes", rr.LineStrips3D(mig, colors=plasma(theta[[i for i, _, b in ev["moves"] if b in members]]),
                                                        radii=0.03))

        fund = np.array([0.0, 0.0, FUND_Z])
        beams = [arc(fund, tops[g][0] + [0, 0, tops[g][2]], 3.0, 24) for g, _, _ in ev["rounds"] if g in tops]
        rr.log(f"{P}/cidade/aportes", rr.LineStrips3D(
            beams, colors=[COLORS[k] for g, _, k in ev["rounds"] if g in tops],
            radii=[0.06 + 0.04 * np.sqrt(I) for g, I, _ in ev["rounds"] if g in tops]))
        rr.log(f"{P}/cidade/fundo", rr.Points3D([fund], radii=[0.8 + 0.25 * np.sqrt(st["budget"])],
                                                colors=[COLORS["seed"]], labels=[f"fundos: {st['budget']:.0f}/mês"]))

        R = 2.2 * SPACING * np.sqrt(max(self.next_slot, 1))
        rain_rng = np.random.default_rng(10_000 + t)  # rng próprio: não toca o da simulação
        n_rain = int(6 * st["budget"])
        ang, rad = rain_rng.uniform(0, 2 * np.pi, n_rain), R * np.sqrt(rain_rng.uniform(0, 1, n_rain))
        rain = np.c_[rad * np.cos(ang), rad * np.sin(ang), rain_rng.uniform(1, FUND_Z, n_rain)]
        rr.log(f"{P}/cidade/liquidez", rr.Points3D(rain, colors=[(*COLORS["rain"], 150)] * n_rain, radii=0.05))

        exits = [(g, k) for g, k, _ in ev["exits"] if g in tops]
        rr.log(f"{P}/cidade/saidas", rr.LineStrips3D(
            [[tops[g][0] + [0, 0, tops[g][2]], tops[g][0] + [0, 0, 60 if k == "ipo" else 18]] for g, k in exits],
            colors=[COLORS[k] for _, k in exits], radii=0.35))
        craters = [self.pos[g] + [0, 0, 0.05] for g, backed in ev["deaths"] if backed and g in self.pos]
        rr.log(f"{P}/cidade/mortes", rr.Points3D(craters, colors=[COLORS["death"]] * len(craters), radii=0.9))
        for g, _ in ev["deaths"]:
            self.release(g)

        s = np.clip((st["selic"] - 0.02) / 0.13, 0, 1)
        ground = (np.array([40, 90, 200]) * (1 - s) + np.array([200, 40, 40]) * s).astype(int)
        rr.log(f"{P}/cidade/chao", rr.Boxes3D(centers=[[0, 0, -0.06]], half_sizes=[[R, R, 0.05]],
                                              colors=[(*ground, 120)], fill_mode="solid"))

        n_over = sum(1 for g in vc if g in members and waterfall(m * O[g] + vc[g]["cash"], vc[g]["P"], vc[g]["phi"],
                                                                st["participating"])[1] <= 1e-9)
        sizes = np.array([len(v) for v in members.values()])
        for name, val in [("juros/selic_pct", 100 * st["selic"]), ("juros/fed_funds_pct", 100 * st["ff"]),
                          ("capital/orcamento_fundos", st["budget"]), ("capital/investido", st["invested"]),
                          ("capital/premio_valuation_pct", 100 * st["premium"]),
                          ("firmas/investidas", len(vc)), ("firmas/overhang", n_over),
                          ("firmas/scaleups_20mais", int((sizes >= 20).sum())), ("firmas/total", len(members))]:
            rr.log(f"{P}/series/{name}", rr.Scalars(val))
        for g, I, k in ev["rounds"]:
            rr.log(f"{P}/eventos", rr.TextLog(f"{k}: firma {g} recebe {I:.0f}", level="INFO" if k != "down" else "WARN"))
        for g in ev["refused"]:
            rr.log(f"{P}/eventos", rr.TextLog(f"fundador da firma {g} recusa rodada (piso de participação)", level="WARN"))
        for g, k, V in ev["exits"]:
            rr.log(f"{P}/eventos", rr.TextLog(f"{k.upper()}: firma {g} sai a V={V:.0f}", level="INFO"))
        for g, backed in ev["deaths"]:
            if backed:
                rr.log(f"{P}/eventos", rr.TextLog(f"firma investida {g} morre", level="ERROR"))


def blueprint(prefixes):
    cities = [rrb.Spatial3DView(origin=f"/{p}/cidade", name=f"cidade: {p}") for p in prefixes]
    series = [rrb.TimeSeriesView(origin="/", contents=[f"/{p}/series/{grp}/**" for p in prefixes], name=title)
              for grp, title in [("juros", "juros (%)"), ("capital", "capital"), ("firmas", "firmas")]]
    logs = [rrb.TextLogView(origin=f"/{p}/eventos", name=f"eventos: {p}") for p in prefixes]
    return rrb.Blueprint(
        rrb.Horizontal(
            rrb.Horizontal(*cities) if len(cities) > 1 else cities[0],
            rrb.Vertical(*series, rrb.Tabs(rrb.TextDocumentView(origin="/legenda", name="legenda"), *logs)),
            column_shares=[3, 1.4]),
        rrb.TimePanel(state="expanded"), collapse_panels=False)


def viewer_path():
    """rerun.exe pode estar numa pasta Scripts fora do PATH (ex.: Python da Microsoft Store)."""
    if shutil.which("rerun"):
        return None
    for scheme in (f"{os.name}_user", sysconfig.get_default_scheme()):
        exe = os.path.join(sysconfig.get_path("scripts", scheme), "rerun.exe" if os.name == "nt" else "rerun")
        if os.path.exists(exe):
            return exe
    raise SystemExit("visualizador do Rerun não encontrado: pip install rerun-sdk, ou use --save arquivo.rrd")


def parse_set(pairs):
    out = {}
    for kv in pairs:
        k, v = kv.split("=", 1)
        if k not in BASE:
            raise SystemExit(f"parâmetro desconhecido: {k} (veja axtell_vc.BASE)")
        try:
            out[k] = ast.literal_eval(v)
        except (ValueError, SyntaxError):
            out[k] = v
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--compare", nargs="+", default=["real"], metavar="CENARIO",
                    help="cenários de rate_path: real selic_const selic_smooth selic_low ff_const both_const")
    ap.add_argument("--set", nargs="*", default=[], metavar="PARAM=VALOR")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--start", type=int, default=-24, help="primeiro mês desenhado (0 = jan/2019)")
    ap.add_argument("--save", help="grava .rrd em vez de abrir o visualizador")
    args = ap.parse_args()
    kw = parse_set(args.set)

    rr.init("cidade_das_firmas")
    if args.save:
        rr.save(args.save, default_blueprint=blueprint(args.compare))
    else:
        rr.spawn(executable_path=viewer_path(), default_blueprint=blueprint(args.compare))
    rr.log("/", rr.ViewCoordinates.RIGHT_HAND_Z_UP, static=True)
    rr.log("/legenda", rr.TextDocument(LEGEND, media_type=rr.MediaType.MARKDOWN), static=True)
    for sc in args.compare:
        print(f"simulando {sc} (semente {args.seed}) {kw or ''}...", flush=True)
        simulate_vc(seed=args.seed, observer=CityObserver(sc, start=args.start), scenario=sc, **kw)
    print("pronto" + (f": {args.save}" if args.save else ""))


if __name__ == "__main__":
    main()
