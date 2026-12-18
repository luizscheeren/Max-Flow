from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

PLOTS = Path(__file__).resolve().parent / "plot"
PLOTS.mkdir(exist_ok=True)

ALGOS = ["Ford-Fulkerson", "EdmondsKarp", "Dinic", "PushRelabel"]
COLORS = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]

# (arquivo, vertices, arestas, medias_ciclos, desvios_ciclos, medias_us, desvios_us, medias_ram, desvios_ram)
DATA = {
    "Deconv": [
        (
            "graph3x3.max", 2002, 47872,
            [737573779522.19, 80557564420.93, 28362196517.78, 116878931.33],
            [9606114551.07, 441532135.33, 670505720.69, 2378740.22],
            [321297146.15, 35091962.96, 12354950.81, 50905.37],
            [4184522.15, 192337.35, 292081.08, 1036.03],
            [6.54, 6.39, 6.48, 6.43],
            [0.0325, 0.0075, 0.0042, 0.0079],
        ),
        (
            "graph5x5.max", 2002, 139600,
            [None, 631080493527.59, 161360978155.33, 466012325.07],
            [None, 1767528755.09, 449881638.48, 29751478.36],
            [None, 274907233.44, 70291027.48, 202992.22],
            [None, 769959.53, 195974.44, 12960.07],
            [11.34, 11.03, 11.12, 11.04],
            [0.0, 0.0096, 0.0104, 0.0058],
        ),
    ],
    "Deep": [
        (
            "deeplogismos.5.bbk.max", 340202, 2717499,
            [1807795934365.80, 356247366073.90, 369144882639.90, None],
            [27591996883.97, 1358124341.41, 706013740.26, None],
            [787502023.80, 155186491.70, 160804836.30, None],
            [12019472.67, 591618.49, 307549.66, None],
            [158.31, 158.30, 158.58, 158.27],
            [0.1815, 0.1284, 0.1578, 0.0],
        ),
        (
            "deeplogismos.8.bbk.max", 669402, 5348653,
            [786292349387.30, 599152633904.90, 641463254521.00, None],
            [14057866127.48, 3273559464.76, 5267333011.31, None],
            [342519964.30, 260999280.40, 279430380.50, None],
            [6123802.47, 1426008.15, 2294524.39, None],
            [287.68, 287.63, 287.80, 287.45],
            [0.3087, 0.6254, 0.3586, 0.0],
        ),
        (
            "deeplogismos.7.bbk.max", 989002, 7903455,
            [5258785908847.00, 1718282644441.20, 1861224857837.00, None],
            [89036968907.78, 15741706740.49, 8620215319.01, None],
            [2290803123.60, 748508736.60, 810777697.00, None],
            [38785790.53, 6857301.52, 3755096.74, None],
            [420.52, 419.83, 415.76, 423.10],
            [0.5072, 0.4145, 0.4428, 0.0],
        ),
    ],
    "Tsukuba": [
        (
            "KZ2-tsukuba13.max", 106850, 532523,
            [1211225143522.67, 2359184730859.67, 1133265974529.00, 188960129127.33],
            [9613057226.68, 8270378809.93, 1960300173.00, 525592020.71],
            [527626562.33, 1001751986.33, 472554612.33, 79438771.67],
            [4187582.10, 1646486.78, 1012483.63, 601300.20],
            [38.85, 38.42, 37.93, 38.74],
            [0.0058, 0.1212, 0.0346, 0.0289],
        ),
        (
            "KZ2-tsukuba9.max", 172132, 1085333,
            [None, None, 5249215191307.67, 6745278570663.33],
            [None, None, 6909547367.72, 7315723726.36],
            [None, None, 2184974870.67, 2764854982.67],
            [None, None, 7018479.85, 1848321.13],
            [59.36, 58.41, 57.80, 59.11],
            [0.0, 0.0, 0.1365, 0.1320],
        ),
        (
            "KZ2-tsukuba3.max", 215623, 1488391,
            [None, None, None, None],
            [None, None, None, None],
            [None, None, None, None],
            [None, None, None, None],
            [73.91, 72.85, 71.59, 73.61],
            [0.0, 0.0, 0.0, 0.0],
        ),
    ],
}

# Indices ajustados por causa do campo `arquivo` no início de cada tupla
METRICS = [
    (3, 4, "Ciclos de CPU (Escala Log)", "ciclos", 1.0),
    (5, 6, "Tempo Médio em Segundos (Escala Log)", "tempo", 1e-6),
    (7, 8, "Uso de RAM em MB (Escala Log)", "ram", 1.0),
]

DIMENSIONS = [
    ("edges", "Número de Arestas", "arestas"),
    ("vertices", "Número de Vértices", "vertices"),
    ("density", "Densidade do Grafo", "densidade"),
]


def get_x_val(v: int, e: int, dim: str) -> float:
    if dim == "edges":
        return float(e)
    if dim == "vertices":
        return float(v)
    return e / (v * (v - 1)) if v > 1 else 0.0


def format_x_label(filename: str, v: int, e: int, dim: str) -> str:
    if dim == "edges":
        extra = f"{e:,} arestas"
    elif dim == "vertices":
        extra = f"{v:,} vértices"
    else:
        dens = get_x_val(v, e, dim)
        extra = f"dens. {dens:.2e}"
    return f"{filename}\n({extra})"


for category, rows in DATA.items():
    slug = category.lower().replace(" ", "_")

    for m_idx, s_idx, m_label, m_suffix, scale in METRICS:
        for dim_key, dim_label, dim_suffix in DIMENSIONS:
            sorted_rows = sorted(rows, key=lambda r: get_x_val(r[1], r[2], dim_key))
            valid_rows = [r for r in sorted_rows if any(val is not None for val in r[m_idx])]

            if not valid_rows:
                continue

            fig, ax = plt.subplots(figsize=(12.5, 6.5))

            x = np.arange(len(valid_rows))
            n_algos = len(ALGOS)
            total_width = 0.8
            bar_width = total_width / n_algos

            for a_idx, algo in enumerate(ALGOS):
                means = []
                stds = []
                for r in valid_rows:
                    val = r[m_idx][a_idx]
                    err = r[s_idx][a_idx]
                    if val is not None and val > 0:
                        means.append(float(val) * scale)
                        stds.append(float(err) * scale if err is not None else 0.0)
                    else:
                        means.append(np.nan)
                        stds.append(0.0)

                offset = (a_idx - (n_algos - 1) / 2.0) * bar_width
                ax.bar(
                    x + offset,
                    means,
                    width=bar_width * 0.92,
                    yerr=stds,
                    capsize=4,
                    color=COLORS[a_idx],
                    edgecolor="black",
                    linewidth=0.6,
                    error_kw={"elinewidth": 1.2, "capthick": 1.2, "ecolor": "#222222"},
                    label=algo,
                    zorder=3,
                )

            ax.set_yscale("log")
            ax.set_xticks(x)
            ax.set_xticklabels(
                [format_x_label(r[0], r[1], r[2], dim_key) for r in valid_rows],
                fontsize=9,
            )
            ax.set_xlabel(f"Instância ({dim_label})")
            ax.set_ylabel(m_label)
            ax.set_title(f"{category} - {m_label} por {dim_label}")

            ymin, ymax = ax.get_ylim()
            ax.set_ylim(ymin * 0.8, ymax * 2.0)

            ax.legend()
            ax.grid(True, which="major", axis="y", linestyle="--", alpha=0.6, zorder=0)
            ax.grid(True, which="minor", axis="y", linestyle=":", alpha=0.3, zorder=0)

            fig.tight_layout()
            fig.savefig(PLOTS / f"{slug}_{m_suffix}_{dim_suffix}.png", dpi=300)
            plt.close(fig)
