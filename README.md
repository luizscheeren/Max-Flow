# Estudo e Análise de Desempenho de Algoritmos de Fluxo Máximo em Diferentes Instâncias

Repositório do Trabalho de Conclusão de Curso (TCC) em Engenharia de Computação (UTFPR — Toledo), contendo as implementações em C++ dos algoritmos **Ford-Fulkerson** (variante DFS com *shuffle*), **Edmonds-Karp**, **Dinic** e **Push-Relabel**, além dos scripts de aferição e geração de gráficos em Python[cite: 91, 92, 119, 120, 122, 131].

## Pré-requisitos e base de dados (DIMACS)

Os ficheiros `.max` não são versionados neste repositório. Antes de compilar ou executar os *benchmarks*:

1. Baixe os ficheiros de instâncias no repositório oficial da DTU: `https://data.dtu.dk/articles/dataset/Min-Cut_Max-Flow_Problem_Instances_for_Benchmarking/17091101`.
2. Extraia os pacotes `.zip` mantendo a separação por categoria dentro da pasta `dimacs/` (ex.: `dimacs_deconv`, `dimacs_deeplogismos`, `dimacs_KZ2`).
3. Certifique-se de que cada instância contém o ficheiro `.max` correspondente (por exemplo como em `graph3x3.max/export/graph3x3.max`).

Estrutura esperada:

```text
Max-Flow/
└── dimacs/
    ├── dimacs_deconv/
    │   ├── graph3x3.max/
    │   │   └── export/
    │   │       └── graph3x3.max
    │   ├── graph5x5.max/
    │   │   └── export/
    │   │       └── graph5x5.max
    │   ├── graph3x3.max.zip
    │   └── graph5x5.max.zip
    ├── dimacs_deeplogismos/
    │   └── ...
    └── dimacs_KZ2/
        └── ...
