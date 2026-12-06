from __future__ import annotations
from itertools import combinations
import math
from scipy.optimize import linprog

class ModelError(ValueError):
    pass


def _number(value, label):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ModelError(f"{label}: informe um número válido.")
    if not math.isfinite(number) or abs(number) > 1_000_000:
        raise ModelError(f"{label}: use um número finito entre −1.000.000 e 1.000.000.")
    return number


def solve_model(payload: dict) -> dict:
    sense = payload.get("sense")
    if sense not in {"maximize", "minimize"}:
        raise ModelError("Escolha maximizar ou minimizar.")
    objective = payload.get("objective") or {}
    cx, cy = _number(objective.get("x"), "Coeficiente de x"), _number(objective.get("y"), "Coeficiente de y")
    rows = payload.get("constraints")
    if not isinstance(rows, list) or not 1 <= len(rows) <= 10:
        raise ModelError("Adicione de 1 a 10 restrições.")

    inequalities, equality_rows, plotted_lines = [], [], []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise ModelError(f"Restrição {index}: formato inválido.")
        a = _number(row.get("x"), f"Restrição {index}, coeficiente de x")
        b = _number(row.get("y"), f"Restrição {index}, coeficiente de y")
        c = _number(row.get("rhs"), f"Restrição {index}, lado direito")
        relation = row.get("relation")
        if relation not in {"<=", ">=", "="}:
            raise ModelError(f"Restrição {index}: escolha ≤, ≥ ou =.")
        plotted_lines.append({"x": a, "y": b, "rhs": c, "relation": relation, "label": f"R{index}"})
        if relation == "<=": inequalities.append(([a, b], c))
        elif relation == ">=": inequalities.append(([-a, -b], -c))
        else: equality_rows.append(([a, b], c))

    A_ub = [entry[0] for entry in inequalities] or None
    b_ub = [entry[1] for entry in inequalities] or None
    A_eq = [entry[0] for entry in equality_rows] or None
    b_eq = [entry[1] for entry in equality_rows] or None
    cost = [cx, cy] if sense == "minimize" else [-cx, -cy]
    result = linprog(cost, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                     bounds=[(0, None), (0, None)], method="highs")

    if result.status == 2:
        return {"status": "infeasible", "message": "As restrições não têm uma região comum no primeiro quadrante.",
                "constraints": plotted_lines, "vertices": [], "objective": {"x": cx, "y": cy}, "sense": sense}
    if result.status == 3:
        return {"status": "unbounded", "message": "A função objetivo pode crescer sem limite dentro da região permitida.",
                "constraints": plotted_lines, "vertices": [], "objective": {"x": cx, "y": cy}, "sense": sense}
    if not result.success:
        raise ModelError("Não foi possível resolver este modelo. Revise os coeficientes e as relações.")

    boundary = [([1.0, 0.0], 0.0), ([0.0, 1.0], 0.0)] + [(list(map(float, r)), float(v)) for r, v in zip(A_ub or [], b_ub or [])] + [(list(map(float, r)), float(v)) for r, v in zip(A_eq or [], b_eq or [])]
    candidates = []
    for (a1, b1), (a2, b2) in combinations(boundary, 2):
        det = a1[0]*b2[1] - a2[0]*b1[1]
        if abs(det) < 1e-10:
            continue
        x = (b1*b2[1] - b2*b1[1]) / det
        y = (a1[0]*b2 - a2[0]*b1) / det
        if x < -1e-7 or y < -1e-7:
            continue
        if any((sense_row[0][0]*x + sense_row[0][1]*y > sense_row[1] + 1e-7) for sense_row in inequalities):
            continue
        if any(abs(eq[0][0]*x + eq[0][1]*y - eq[1]) > 1e-7 for eq in equality_rows):
            continue
        point = (max(0.0, x), max(0.0, y))
        if not any(abs(point[0]-p[0]) < 1e-6 and abs(point[1]-p[1]) < 1e-6 for p in candidates):
            candidates.append(point)

    values = [{"x": round(x, 6), "y": round(y, 6), "value": round(cx*x + cy*y, 6)} for x, y in candidates]
    values.sort(key=lambda item: (item["x"], item["y"]))
    best_x, best_y = map(float, result.x)
    best = {"x": round(best_x, 6), "y": round(best_y, 6), "value": round(cx*best_x + cy*best_y, 6)}
    is_vertex = any(abs(best_x-v["x"]) < 1e-6 and abs(best_y-v["y"]) < 1e-6 for v in values)
    steps = ["A região viável fica no primeiro quadrante, pois x ≥ 0 e y ≥ 0.",
             f"Encontramos {len(values)} vértice(s) viável(is) nas interseções das retas de restrição.",
             "Calculamos a função objetivo em cada vértice e comparamos os valores.",
             f"O melhor ponto é ({best['x']:g}, {best['y']:g}), com Z = {best['value']:g}."]
    return {"status": "optimal", "message": "Solução ótima encontrada.", "sense": sense,
            "objective": {"x": cx, "y": cy}, "constraints": plotted_lines, "vertices": values,
            "optimum": best, "optimalAtVertex": is_vertex, "steps": steps,
            "method": "Método gráfico: avaliação dos vértices da região viável."}
