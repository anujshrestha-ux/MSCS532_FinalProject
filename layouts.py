"""Data layouts for a particle position update.

The HPC bug study (Azad et al., 2023) lists data locality fixes, such as
changing a linked list to a vector. This module compares four layouts that
hold the same data and run the same update step.
"""
import random
from array import array

import numpy as np


class Node:
    """One particle stored as a linked list node (scattered in memory)."""
    __slots__ = ("x", "v", "next")

    def __init__(self, x, v):
        self.x = x
        self.v = v
        self.next = None


class Particle:
    """One particle stored as an object inside a Python list."""
    __slots__ = ("x", "v")

    def __init__(self, x, v):
        self.x = x
        self.v = v


def make_data(n, seed=1):
    """Return two plain lists of n floats (positions and velocities)."""
    rng = random.Random(seed)
    xs = [rng.random() for _ in range(n)]
    vs = [rng.random() for _ in range(n)]
    return xs, vs


# ---- Layout A: linked list (the "before" version) ----------------------
def build_linked(xs, vs, seed=2):
    """Build a linked list. Nodes are linked in shuffled order so that
    traversal jumps around memory, like a list built over a long run."""
    nodes = [Node(x, v) for x, v in zip(xs, vs)]
    order = list(range(len(nodes)))
    random.Random(seed).shuffle(order)
    for a, b in zip(order, order[1:]):
        nodes[a].next = nodes[b]
    return nodes[order[0]]


def step_linked(head, dt):
    node = head
    while node is not None:
        node.x += node.v * dt
        node = node.next


def sum_linked(head):
    total, node = 0.0, head
    while node is not None:
        total += node.x
        node = node.next
    return total


# ---- Layout B: list of objects (array of structures) -------------------
def build_objects(xs, vs):
    return [Particle(x, v) for x, v in zip(xs, vs)]


def step_objects(items, dt):
    for p in items:
        p.x += p.v * dt


def sum_objects(items):
    return sum(p.x for p in items)


# ---- Layout C: contiguous typed arrays (structure of arrays) -----------
def build_arrays(xs, vs):
    return array("d", xs), array("d", vs)


def step_arrays(data, dt):
    x, v = data
    for i in range(len(x)):
        x[i] += v[i] * dt


def sum_arrays(data):
    return sum(data[0])


# ---- Layout D: NumPy contiguous arrays, vectorized ---------------------
def build_numpy(xs, vs):
    return np.array(xs, dtype=np.float64), np.array(vs, dtype=np.float64)


def step_numpy(data, dt):
    x, v = data
    x += v * dt


def sum_numpy(data):
    return float(data[0].sum())


LAYOUTS = {
    "linked list": (build_linked, step_linked, sum_linked),
    "list of objects": (build_objects, step_objects, sum_objects),
    "typed array": (build_arrays, step_arrays, sum_arrays),
    "numpy array": (build_numpy, step_numpy, sum_numpy),
}
