from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

PLOTS = Path(__file__).resolve().parent / "plot"
PLOTS.mkdir(exist_ok=True)

ALGOS = ["Ford-Fulkerson", "EdmondsKarp", "Dinic", "PushRelabel"]
MARKERS = ["o", "s", "^", "d"]

DATA = {
    "Deconv": [
        (2002, 47872, [761373460685.00, 84084061560.33, 30284882445.33, 136178369.33], [331665735.67, 35441301.00, 12648605.33, 50711.67], [6.47, 6.31, 6.40, 6.35]),
        (2002, 139600, [None, 653731754590.33, 170445030780.00, 460208318.67], [None, 275687071.00, 70023184.33, 229907.00], [11.34, 10.95, 11.05, 10.96]),
    ],
    "Deep": [
        (340202, 2717499, [1826508855567.00, 367562597036.00, 384302380642.33, None], [795654751.33, 156243196.67, 160393993.33, None], [158.24, 158.16, 158.45, 158.04]),
        (669402, 5348653, [836113015081.33, 613495062246.33, 653202619078.67, None], [364627967.67, 257930474.33, 275375399.00, None], [287.62, 288.07, 287.66, 287.37]),
        (989002, 7903455, [5288700725180.33, 1751892576930.00, 1886378858109.33, None], [2303831811.33, 735640278.67, 791402895.00, None], [420.02, 419.62, 415.93, 423.09]),
    ],
    "Tsukuba": [
        (106850, 532523, [1211225143522.67, 2359184730859.67, 1133265974529.00, 188960129127.33], [527626562.33, 1001751986.33, 472554612.33, 79438771.67], [38.85, 38.42, 37.93, 38.74]),
        (172132, 1085333, [None, None, 5249215191307.67, 6745278570663.33], [None, None, 2184974870.67, 2764854982.67], [59.36, 58.41, 57.80, 59.11]),
        (215623, 1488391, [None, None, None, None], [None, None, None, None], [73.91, 72.85, 71.59, 73.61]),
    ],
}

METRICS = [
    (0, "Ciclos de CPU (Média)", "ciclos", 1.0, "{:,.0f}"),
    (1, "Tempo Médio (segundos)", "tempo", 1 / 1000.0, "{:,.2f}"),
    (2, "Uso de RAM (MB)", "ram", 1.0, "{:,.2f}"),
]

DIMENSIONS = [
    ("edges", "Número de Arestas", "arestas"),
    ("vertices", "Número de Vértices", "vertices"),
    ("density", "Densidade do Grafo", "densidade"),
]


def get_x(v: int, e: int, dim: str) -> float:
    if dim == "edges":
        return float(e)
    if dim == "vertices":
        return float(v)
    return e / (v * (v - 1)) if v > 1 else 0.0


for category, rows in DATA.items():
    slug = category.lower().replace(" ", "_")

    for m_idx, m_label, m_suffix, scale, fmt in METRICS:
        for dim_key, dim_label, dim_suffix in DIMENSIONS:
            fig, ax = plt.subplots(figsize=(11, 6))
            has_any = False

            for a_idx, algo in enumerate(ALGOS):
                pts = []
                for v, e, cycles, time_ms, ram_mb in rows:
                    metric_series = (cycles, time_ms, ram_mb)[m_idx]
                    val = metric_series[a_idx]
                    if val is not None:
                        pts.append((get_x(v, e, dim_key), float(val) * scale))

                pts.sort(key=lambda p: p[0])
                if pts:
                    has_any = True
                    xs, ys = zip(*pts)
                    ax.plot(
                        xs,
                        ys,
                        marker=MARKERS[a_idx],
                        markersize=8,
                        linestyle="-" if len(pts) > 1 else "None",
                        linewidth=2,
                        label=algo,
                    )

            if not has_any:
                plt.close(fig)
                continue

            ax.set_xlabel(dim_label)
            ax.set_ylabel(m_label)
            ax.set_title(f"{category} - {m_label} por {dim_label}")
            ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda val, _: fmt.format(val)))
            ax.legend()
            ax.grid(True, linestyle="--", alpha=0.6)
            fig.tight_layout()
            fig.savefig(PLOTS / f"{slug}_{m_suffix}_{dim_suffix}.png", dpi=300)
            plt.close(fig)