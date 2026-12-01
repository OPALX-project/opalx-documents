"""Count Enge q-table rows using the production exponent transition rules.

Multiplicity counts retain expanded row counts; merging equal exponent tuples
only avoids storing duplicate rows for this diagnostic. This does not alter
OPALX tables or evaluate floating-point derivatives.
"""
from collections import Counter

states = Counter({(-1, 0): 1})
for order in range(13):
    rows = sum(states.values())
    columns = max(map(len, states)) + 1
    print(order, rows, len(states), columns, rows * (columns - 1))
    next_states = Counter()
    for powers, count in states.items():
        term = list(powers)
        term[0] -= 1
        term[1] += 1
        next_states[tuple(term)] += count
        for k in range(1, len(powers)):
            if powers[k] > 0:
                term = list(powers)
                if k == len(powers) - 1:
                    term.append(0)
                term[k] -= 1
                term[k + 1] += 1
                next_states[tuple(term)] += count
    states = next_states
