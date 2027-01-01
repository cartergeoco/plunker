"""Fewer and larger pieces in the texture layout, for those who want them: `import layout` is enough.
Skin with warts, fur and folds falls apart into thousands of crumbs of one to five triangles, and each of them gets a margin of its own.
Here they join the neighbour they share the longest border with. Only small pictures need it: in a draft the margins of 3300 crumbs leave 6 %
to the alien, in a real build still 35 %."""
import heapq
import math

import numpy as np

import kit


def charts(normal, area, triangles, a, b, length, limit, bend=0.72, aside=80, few=24):
    """The number of the chart of each face. normal, area, triangles: of the faces; a, b, length: two faces that share an edge, and how long it is.
    First as in the kit: from the largest free face to all neighbours that look the same way, limit degrees at most. Then whatever is tiny joins
    a neighbour that looks the same way, aside degrees at most, as long as the two together bend less than half a tube
    (bend: 1 is flat, 0.64 half a tube, 0 a whole one)."""
    beside = [[] for _ in area]
    for i, j in zip(a.tolist(), b.tolist()):
        beside[i].append(j)
        beside[j].append(i)
    chart, near = np.full(len(area), -1), math.cos(math.radians(limit))
    for seed in np.argsort(-area, kind="stable").tolist():
        if chart[seed] >= 0:
            continue
        chart[seed], stack, ahead = seed, [seed], normal @ normal[seed]
        while stack:
            for f in beside[stack.pop()]:
                if chart[f] < 0 and ahead[f] > near:
                    chart[f] = seed
                    stack.append(f)
    chart = np.unique(chart, return_inverse=True)[1]
    count, tiny = chart.max() + 1, area.sum() / 3000
    size, faces = np.bincount(chart, area, count), np.bincount(chart, triangles, count)
    way = np.stack([np.bincount(chart, area * normal[:, k], count) for k in range(3)], 1)
    border = [{} for _ in range(count)]
    for i, j, far in zip(chart[a].tolist(), chart[b].tolist(), length.tolist()):
        if i != j:
            border[i][j] = border[i].get(j, 0) + far
            border[j][i] = border[j].get(i, 0) + far
    host, turn = list(range(count)), math.cos(math.radians(aside))
    todo = [(size[i], i) for i in range(count)]
    heapq.heapify(todo)
    while todo:
        was, i = heapq.heappop(todo)
        if host[i] != i or was != size[i] or (size[i] > tiny and faces[i] >= few):
            continue
        fits = [(far, j) for j, far in border[i].items()
                if way[i] @ way[j] > turn * np.linalg.norm(way[i]) * np.linalg.norm(way[j]) and np.linalg.norm(way[i] + way[j]) > bend * (size[i] + size[j])]
        if not fits:
            continue
        j = max(fits)[1]
        host[i], size[j], faces[j], way[j] = j, size[i] + size[j], faces[i] + faces[j], way[i] + way[j]
        for k, far in border[i].items():
            del border[k][i]
            if k != j:
                border[j][k] = border[j].get(k, 0) + far
                border[k][j] = border[k].get(j, 0) + far
        heapq.heappush(todo, (size[j], j))
    for i in range(count):
        while host[host[i]] != host[i]:
            host[i] = host[host[i]]
    return np.array(host)[chart]


def mark_charts(me, limit=62):
    """Instead of kit._mark_charts: puts the seams and returns how many charts there are."""
    normal, area, many = np.empty(len(me.polygons) * 3, "f4"), np.empty(len(me.polygons), "f4"), np.empty(len(me.polygons), "i4")
    edge, ends, co = np.empty(len(me.loops), "i4"), np.empty(len(me.edges) * 2, "i4"), np.empty(len(me.vertices) * 3, "f4")
    me.polygons.foreach_get("normal", normal)
    me.polygons.foreach_get("area", area)
    me.polygons.foreach_get("loop_total", many)
    me.loops.foreach_get("edge_index", edge)
    me.edges.foreach_get("vertices", ends)
    me.vertices.foreach_get("co", co)
    ends, co = ends.reshape(-1, 2), co.reshape(-1, 3)
    order, face = np.argsort(edge, kind="stable"), np.repeat(np.arange(len(area)), many)
    edge, face = edge[order], face[order]
    shared = edge[1:] == edge[:-1]
    a, b, edge = face[:-1][shared], face[1:][shared], edge[1:][shared]
    chart = charts(normal.reshape(-1, 3), area, many - 2, a, b, np.linalg.norm(co[ends[edge, 0]] - co[ends[edge, 1]], axis=1), limit)
    seam = np.zeros(len(me.edges), bool)
    seam[edge[chart[a] != chart[b]]] = True
    me.edges.foreach_set("use_seam", seam)
    me.update()
    return len(np.unique(chart))


kit._mark_charts = mark_charts
