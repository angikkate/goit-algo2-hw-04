
from collections import deque, defaultdict

# ---------- Побудова графа ----------
def build_graph():
    source = "Джерело"
    sink = "Сток"
    terminals = ["Термінал 1", "Термінал 2"]
    warehouses = ["Склад 1", "Склад 2", "Склад 3", "Склад 4"]
    shops = [f"Магазин {i}" for i in range(1, 15)]

    capacities = defaultdict(dict)

    def add(u, v, c):
        capacities[u][v] = c

    # Джерело -> Термінали
    add("Джерело", "Термінал 1", 60)
    add("Джерело", "Термінал 2", 55)

    # Термінали -> Склади
    add("Термінал 1", "Склад 1", 25)
    add("Термінал 1", "Склад 2", 20)
    add("Термінал 1", "Склад 3", 15)

    add("Термінал 2", "Склад 3", 15)
    add("Термінал 2", "Склад 4", 30)
    add("Термінал 2", "Склад 2", 10)

    # Склади -> Магазини
    add("Склад 1", "Магазин 1", 15)
    add("Склад 1", "Магазин 2", 10)
    add("Склад 1", "Магазин 3", 20)

    add("Склад 2", "Магазин 4", 15)
    add("Склад 2", "Магазин 5", 10)
    add("Склад 2", "Магазин 6", 25)

    add("Склад 3", "Магазин 7", 20)
    add("Склад 3", "Магазин 8", 15)
    add("Склад 3", "Магазин 9", 10)

    add("Склад 4", "Магазин 10", 20)
    add("Склад 4", "Магазин 11", 10)
    add("Склад 4", "Магазин 12", 15)
    add("Склад 4", "Магазин 13", 5)
    add("Склад 4", "Магазин 14", 10)

    incoming = defaultdict(int)
    for u, targets in capacities.items():
        for v, c in targets.items():
            incoming[v] += c
    for shop in shops:
        add(shop, "Сток", incoming.get(shop, 0))

    nodes = [source, sink] + terminals + warehouses + shops
    return nodes, capacities, source, sink, terminals, warehouses, shops

# ---------- Алгоритм Едмондса–Карпа ----------
def edmonds_karp(nodes, capacities, source, sink):
    flow = defaultdict(lambda: defaultdict(int))
    max_flow = 0

    while True:
        parent = {n: None for n in nodes}
        parent[source] = source
        q = deque([source])
        while q and parent[sink] is None:
            u = q.popleft()
            for v, cap in capacities.get(u, {}).items():
                residual = cap - flow[u][v]
                if residual > 0 and parent[v] is None:
                    parent[v] = u
                    q.append(v)
            for v in nodes:
                if parent[v] is None and flow[v].get(u, 0) > 0:
                    parent[v] = u
                    q.append(v)
        if parent[sink] is None:
            break

        v = sink
        bottleneck = float('inf')
        while v != source:
            u = parent[v]
            cap_uv = capacities.get(u, {}).get(v, 0)
            residual = cap_uv - flow[u][v] if cap_uv - flow[u][v] > 0 else flow[v].get(u, 0)
            bottleneck = min(bottleneck, residual)
            v = u

        if bottleneck == 0 or bottleneck == float('inf'):
            break

        v = sink
        while v != source:
            u = parent[v]
            cap_uv = capacities.get(u, {}).get(v, 0)
            if cap_uv - flow[u][v] > 0:
                flow[u][v] += bottleneck
            else:
                flow[v][u] -= bottleneck
            v = u

        max_flow += bottleneck

    return max_flow, flow

# ---------- Атрибути потоку ----------
def attribute_terminal_to_shop(terminals, warehouses, shops, flow):
    term_to_w = defaultdict(dict)
    inflow_w = defaultdict(float)
    for t in terminals:
        for w, val in flow[t].items():
            if val > 0:
                term_to_w[t][w] = val
                inflow_w[w] += val

    w_to_shop = defaultdict(dict)
    for w in warehouses:
        for s, val in flow[w].items():
            if val > 0:
                w_to_shop[w][s] = val

    term_shop = {t: {s: 0.0 for s in shops} for t in terminals}
    for w in warehouses:
        total_in = inflow_w.get(w, 0)
        if total_in == 0:
            continue
        for s, out_ws in w_to_shop.get(w, {}).items():
            for t in terminals:
                a = term_to_w.get(t, {}).get(w, 0)
                if a == 0:
                    continue
                term_shop[t][s] += out_ws * (a / total_in)

    for t in term_shop:
        for s in term_shop[t]:
            term_shop[t][s] = round(term_shop[t][s], 2)
    return term_shop

# ---------- Головна функція ----------
def main():
    nodes, capacities, source, sink, terminals, warehouses, shops = build_graph()
    maxf, flow = edmonds_karp(nodes, capacities, source, sink)

    print("=== Результат ===")
    print(f"Максимальний потік у мережі: {maxf} одиниць\n")

    term_shop = attribute_terminal_to_shop(terminals, warehouses, shops, flow)

    print("Термінал\tМагазин\tФактичний Потік (одиниць)")
    for t in terminals:
        for s in shops:
            print(f"{t}\t{s}\t{term_shop[t][s]}")
    print()

    term_totals = {t: round(sum(term_shop[t].values()), 2) for t in terminals}
    shop_totals = {s: round(sum(term_shop[t][s] for t in terminals), 2) for s in shops}

    # Відповіді
    max_term = max(term_totals.items(), key=lambda x: x[1])
    edges = sorted(
        [((u, v), c) for u, targets in capacities.items() for v, c in targets.items()
         if u not in ("Джерело", "Сток") and v not in ("Джерело", "Сток")],
        key=lambda x: x[1]
    )
    min_edges = ", ".join(f"{u}->{v}({c})" for (u, v), c in edges[:3])
    min_shops = sorted(shop_totals.items(), key=lambda x: x[1])[:3]
    min_shop_str = ", ".join(f"{s}({v})" for s, v in min_shops)

    print("1) Найбільший потік: ", f"{max_term[0]} ({max_term[1]})")
    print("2) Вузькі місця: ", min_edges)
    print("3) Найменше товарів отримали: ", min_shop_str)
    print("4) Рекомендація: збільшити пропускну здатність цих маршрутів.")
    print("\nОтримано оптимальний потік у мережі.")

if __name__ == "__main__":
    main()
