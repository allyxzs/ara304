<div align="center">
  <img src="static/ara304-mark.svg" alt="ARA 304" width="112" height="112" />
  <h1>ARA 304 — Optima</h1>
  <p><strong>Otimização linear em duas variáveis, da modelagem à melhor decisão.</strong></p>
  <p>
    <img src="https://img.shields.io/badge/vers%C3%A3o-1.0.0-a6d776?style=for-the-badge" alt="Versão 1.0.0" />
    <img src="https://img.shields.io/badge/Python-3.10%2B-7ce7c2?style=for-the-badge&logo=python&logoColor=10131b" alt="Python 3.10+" />
    <img src="https://img.shields.io/badge/licen%C3%A7a-MIT-9dbaff?style=for-the-badge" alt="Licença MIT" />
  </p>
</div>

## Decisões em um plano claro

O ARA 304 transforma um problema de programação linear em uma exploração visual. Defina o objetivo e as restrições; o agente identifica os vértices candidatos, calcula o valor da função objetivo em cada um e destaca a melhor combinação no gráfico.

<div align="center">
  <img src="assets/preview.svg" alt="Prévia do ARA 304 com um problema de otimização, resultado Z igual a 34 e região viável destacada" width="100%" />
  <br />
  <em>Uma visão do modelo, da região permitida e da solução ótima.</em>
</div>

## A região viável ganha forma

<p align="center">
  <img src="assets/optima-demo.gif" alt="Demonstração animada do modelo sendo reduzido a vértices e à solução ótima" width="720" />
</p>

## O que o agente resolve

- **Maximização ou minimização** de uma função linear `Z = ax + by`.
- **Até dez restrições** lineares com `≤`, `≥` ou `=`.
- **Não negatividade** padrão: `x ≥ 0` e `y ≥ 0`.
- **Mapa gráfico** das retas, vértices candidatos, região viável e ponto ótimo.
- **Explicação em etapas** do método gráfico e do valor da solução.
- **Diagnóstico de modelos inviáveis** e funções objetivo sem limite.

### Exemplo

Maximize `Z = 3x + 5y`, sujeito a:

```text
x + y ≤ 8
2x + y ≤ 11
x ≤ 6
y ≤ 5
x, y ≥ 0
```

A melhor combinação é `x = 3`, `y = 5`, com `Z = 34`.

## Inicie localmente

**Requisitos:** Python 3.10 ou superior.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn ara304.app:app --reload
```

Abra `http://127.0.0.1:8000` no navegador. A documentação interativa da API está em `/docs`.

### Endpoint

`POST /api/optimize` recebe a função objetivo e a lista de restrições. Exemplo:

```json
{
  "sense": "maximize",
  "objective": { "x": 3, "y": 5 },
  "constraints": [
    { "x": 1, "y": 1, "relation": "<=", "rhs": 8 },
    { "x": 2, "y": 1, "relation": "<=", "rhs": 11 },
    { "x": 1, "y": 0, "relation": "<=", "rhs": 6 },
    { "x": 0, "y": 1, "relation": "<=", "rhs": 5 }
  ]
}
```

## Estrutura do projeto

```text
ara304/       serviço FastAPI e solver de otimização
static/       interface responsiva e identidade visual
assets/       prévia da interface e demonstração animada
```

## Tecnologias

**Python · FastAPI · SciPy · HTML · CSS · JavaScript · SVG**

## Licença

Distribuído sob a licença MIT. Consulte [`LICENSE`](LICENSE).
