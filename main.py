"""64-Maze Blitz solver: shortest 4-directional path S -> E per maze.

Grader contract (kit RULES.txt): read /input/<id>.in, write /output/<id>.out.
Standard input/output are NOT used in grading; stdin/stdout is only a local
fallback so the listing's sample check (`python3 main.py < sample.txt`) works.

Method: bit-parallel BFS, two shapes picked per maze by wall density.
  * Few walls (< 30%): one giant int holds the whole grid. A BFS layer is a
    handful of bigint shifts/ors over the full grid -- fastest when the
    frontier spans many rows (open grids, caves, E boxed in a pocket).
  * Many walls (>= 30%): one int per row, frontier as a dict of active
    rows. A BFS layer touches only rows near the frontier -- fastest when
    the frontier stays narrow but the path is long (serpentine, braided
    and perfect mazes, dense random walls).
Both were benchmarked against each other and against a naive deque BFS on
the kit's practice test and on generated worst cases (open 120x120,
serpentine with ~7000-step answers, dense walls, E boxed in a pocket);
every answer matched the naive BFS.
"""

import os
import sys


def _masks(rows, rows_n, cols_n):
    """Per-row open-cell masks (bit c = column c), S/E positions, wall count."""
    open_masks = []
    start_r = start_c = end_r = end_c = -1
    walls = 0
    for i, row in enumerate(rows):
        walls += row.count(b'#')
        mask = 0
        col = 0
        for part in row.split(b'#'):
            ln = len(part)
            if ln:
                mask |= ((1 << ln) - 1) << col
            col += ln + 1
        open_masks.append(mask)
        j = row.find(b'S')
        if j >= 0:
            start_r, start_c = i, j
        j = row.find(b'E')
        if j >= 0:
            end_r, end_c = i, j
    return open_masks, start_r, start_c, end_r, end_c, walls


def _bfs_rows(open_masks, start_r, start_c, end_r, end_c, rows_n):
    """Bit-parallel BFS, one int per row; only active rows are touched."""
    end_bit = 1 << end_c
    visited = [0] * rows_n
    visited[start_r] = 1 << start_c
    frontier = {start_r: 1 << start_c}
    layer = 0
    while frontier:
        layer += 1
        new = {}
        todo = set()
        for r in frontier:
            todo.add(r - 1)
            todo.add(r)
            todo.add(r + 1)
        for r in todo:
            if r < 0 or r >= rows_n:
                continue
            f = frontier.get(r, 0)
            m = ((f << 1) | (f >> 1) | frontier.get(r - 1, 0)
                 | frontier.get(r + 1, 0)) & open_masks[r] & ~visited[r]
            if m:
                new[r] = m
                if r == end_r and m & end_bit:
                    return layer
        for r, m in new.items():
            visited[r] |= m
        frontier = new
    return -1


def _bfs_single(open_masks, start_r, start_c, end_r, end_c, rows_n, cols_n):
    """Bit-parallel BFS, one int for the whole grid (bit r*C+c = cell)."""
    open_mask = 0
    for i, m in enumerate(open_masks):
        open_mask |= m << (i * cols_n)
    full = (1 << (rows_n * cols_n)) - 1
    col_first = 0
    col_last = 0
    for i in range(rows_n):
        col_first |= 1 << (i * cols_n)
        col_last |= 1 << (i * cols_n + cols_n - 1)
    end_bit = 1 << (end_r * cols_n + end_c)
    visited = 1 << (start_r * cols_n + start_c)
    frontier = visited
    layer = 0
    while frontier:
        layer += 1
        nxt = (((frontier << 1) & ~col_first) | ((frontier >> 1) & ~col_last)
               | (frontier << cols_n) | (frontier >> cols_n)
               ) & open_mask & ~visited & full
        if nxt & end_bit:
            return layer
        visited |= nxt
        frontier = nxt
    return -1


def shortest(rows, rows_n, cols_n):
    """Fewest 4-directional steps from S to E in one maze, or -1."""
    open_masks, sr, sc, er, ec, walls = _masks(rows, rows_n, cols_n)
    if walls * 10 < rows_n * cols_n * 3:
        return _bfs_single(open_masks, sr, sc, er, ec, rows_n, cols_n)
    return _bfs_rows(open_masks, sr, sc, er, ec, rows_n)


def solve(data):
    toks = data.split()
    total = int(toks[0])
    pos = 1
    answers = []
    for _ in range(total):
        r = int(toks[pos])
        c = int(toks[pos + 1])
        pos += 2
        answers.append(shortest(toks[pos:pos + r], r, c))
        pos += r
    return answers


def main():
    try:
        names = os.listdir('/input')
    except OSError:
        names = []
    ins = [n for n in names if n.endswith('.in')]
    if ins:
        name = ins[0]
        with open(os.path.join('/input', name), 'rb') as fh:
            data = fh.read()
        answers = solve(data)
        os.makedirs('/output', exist_ok=True)
        with open(os.path.join('/output', name[:-3] + '.out'), 'wb') as fh:
            fh.write(('\n'.join(map(str, answers)) + '\n').encode())
        return
    # Local fallback: stdin -> stdout (sample check only, never in grading).
    data = sys.stdin.buffer.read()
    if data:
        answers = solve(data)
        sys.stdout.write('\n'.join(map(str, answers)) + '\n')


if __name__ == '__main__':
    main()
