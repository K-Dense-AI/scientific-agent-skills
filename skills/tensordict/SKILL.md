---
name: tensordict
description: Keeps the tensors of a PyTorch simulation, dataset, or trajectory together as one object with tensordict (TensorDict and TensorClass), so that indexing, stacking, device moves, saving, and torch.compile apply to all of them at once. Use when writing the state classes of a PyTorch simulation or library (particles, molecules, meshes, fields), batching systems of different sizes, or writing trajectories larger than memory. For chunked arrays in cloud storage use zarr-python; for graph neural networks use torch-geometric.
license: MIT
compatibility: Requires Python 3.10+, PyTorch 2.11+, and tensordict 0.16+. Needs no credentials, and no network access once installed.
metadata:
  version: "1.0"
  skill-author: Peter Sharpe
  last-reviewed: "2027-01-01"
  upstream-version: "0.17.0"
---

# tensordict

## When to use

Use this skill when PyTorch code carries several tensors that share their leading dimensions: the positions, velocities, and masses of many particle systems, the fields of a flow solver, the samples of a dataset. `TensorDict` is a dict of such tensors, and `TensorClass` a dataclass of them. Indexing, reshaping, stacking, `.to(device)`, arithmetic, and saving apply to every field at once, so the code needs no `to()`, `__getitem__`, `save()`, or collate function of its own.

Use something else for tables to filter, group, and join (Polars, pandas), arrays with labeled coordinates (Xarray), and chunked arrays in cloud storage (Zarr). For one or two tensors, or a tight loop over tiny ones, use plain tensors: each operation on a container adds tens of microseconds.

## Install

```bash
uv pip install "tensordict>=0.16"
```

It is one pure-Python wheel for PyTorch 2.11 or later. Releases are not paired with PyTorch versions, so there is nothing to pin to match. This guide targets **tensordict 0.17.0**, released **2027-01-01**. Its Python code was run with 0.17.0 and 0.16.2 on PyTorch 2.11, 2.15, and 2.16.

## Workflow

1. List the quantities with their units, dtypes, and shapes. The leading dimensions that all of them share (time, system, particle) are the batch size. The rest, such as the 3 of a vector, belongs to each field.
2. Choose the container:

   | Data | Container |
   | --- | --- |
   | Fixed, named fields, and methods that act on them (the state of a simulation, a sample) | `TensorClass` |
   | Names known only at run time, or nested groups (a set of variables, model parameters) | `TensorDict` |
   | Systems of different sizes, to compute on together | one flat `TensorClass` with an index field (below) |
   | Systems of different sizes, to store and read one by one | `lazy_stack` of either |

3. Write each method for one system with any number of leading dimensions (`[..., 3]`). It then runs on one system, a batch, and a trajectory without `vmap` or loops.
4. Put quantities with other leading dimensions, such as one energy per system or the connectivity of a mesh, in an object of their own.
5. Before a long run, make the three checks under [Check the physics](#check-the-physics) on a short one.

## Simulate a batch of systems

```python
import torch
from tensordict import TensorClass

G, SOFTENING = 1.0, 0.01  # units with G = 1


class Bodies(TensorClass):
    pos: torch.Tensor  # [*batch, bodies, 3]
    vel: torch.Tensor  # [*batch, bodies, 3]
    mass: torch.Tensor  # [*batch, bodies]

    def acceleration(self) -> torch.Tensor:
        r = self.pos.unsqueeze(-3) - self.pos.unsqueeze(-2)  # from each body to each other one
        d2 = r.square().sum(-1, keepdim=True) + SOFTENING**2
        return G * (self.mass[..., None, :, None] * r / d2**1.5).sum(-2)

    def step(self, dt: float) -> "Bodies":  # velocity Verlet
        half = self.vel + 0.5 * dt * self.acceleration()
        moved = self.replace(pos=self.pos + dt * half)
        return moved.replace(vel=half + 0.5 * dt * moved.acceleration())

    def energy(self) -> torch.Tensor:  # one value for each system
        kinetic = 0.5 * (self.mass * self.vel.square().sum(-1)).sum(-1)
        r = self.pos.unsqueeze(-3) - self.pos.unsqueeze(-2)
        distance = (r.square().sum(-1) + SOFTENING**2).sqrt()
        pairs = self.mass.unsqueeze(-1) * self.mass.unsqueeze(-2) / distance
        return kinetic - G * pairs.triu(1).sum((-2, -1))


torch.manual_seed(0)
systems, bodies, steps, dt = 8, 16, 200, 1e-3
start = Bodies(
    pos=torch.randn(systems, bodies, 3, dtype=torch.float64),
    vel=0.1 * torch.randn(systems, bodies, 3, dtype=torch.float64),
    mass=(0.5 + torch.rand(systems, bodies, dtype=torch.float64)) / bodies,
    batch_size=[systems, bodies],  # the dimensions that all fields share
)
start = start.to("cuda" if torch.cuda.is_available() else "cpu")
one = start[0]  # Bodies, batch_size [16]
heavy = start[start.mass > 1 / bodies]  # a mask over the batch dimensions
```

`torch.compile(Bodies.step)` compiles the step.

## Write a trajectory larger than memory

Reserve one file per field, then write each step into it. Reading maps the files and loads only the part that is indexed.

```python
import tempfile

path = tempfile.mkdtemp()  # use a new folder on a large disk
trajectory = start.unsqueeze(0).expand(steps, systems, bodies).memmap_like(path, existsok=False)
state = start
for i in range(steps):
    state = state.step(dt)
    trajectory[i] = state

trajectory = Bodies.load_memmap(path)  # batch_size [200, 8, 16]
energy = trajectory[::10].energy()  # [20, 8]
```

Units, the time step, and the version of the code are not stored: write them to a file next to the data.

## Compute on systems of different sizes

`lazy_stack` keeps the systems apart, so code computes on them one by one. To compute on many molecules, meshes, or graphs in one call, put the atoms of all systems in one `TensorClass`, with a field that says which system each belongs to:

```python
class Atoms(TensorClass):
    pos: torch.Tensor  # [atoms, 3]
    number: torch.Tensor  # [atoms], the atomic number
    system: torch.Tensor  # [atoms], the index of the system


def pack(systems: list[Atoms]) -> Atoms:
    return torch.cat([s.replace(system=torch.full_like(s.system, i)) for i, s in enumerate(systems)])


def make(n: int) -> Atoms:
    zeros = torch.zeros(n, dtype=torch.long)
    return Atoms(pos=torch.rand(n, 3), number=zeros + 1, system=zeros, batch_size=[n])


atoms = pack([make(5), make(3)])  # batch_size [8]
n_atoms = torch.bincount(atoms.system, minlength=2)
centers = atoms.pos.new_zeros(2, 3).index_add(0, atoms.system, atoms.pos) / n_atoms.unsqueeze(-1)
second = atoms[atoms.system == 1]  # batch_size [3]
```

Values per system, such as the lattice or the energy, go in a second `TensorClass` with `batch_size=[systems]`. Bonds and mesh elements hold the numbers of their atoms or nodes: when you pack them, add the number of the first atom or node of their system. From tensordict 0.17 on, a `Packed` field (experimental) does this bookkeeping. `Packed`, nested tensors, and padding are described under [layouts for samples of different sizes](https://docs.pytorch.org/tensordict/stable/variable_size_batches.html).

## Check the physics

```python
# 1. A batch gives the same result as one system at a time.
torch.testing.assert_close(start.step(dt)[3], start[3].step(dt))

# 2. Conserved quantities stay constant. Halve the time step and double the number of steps: the drift falls by about 4.
# If it does not, the time step is too long for the closest encounters.
initial = start.energy().cpu()  # the files are read into CPU memory
drift = ((energy - initial) / initial).abs().max()
assert drift < 1e-6

# 3. The trajectory on disk is complete, and is the one that was computed.
assert (trajectory[-1] == state.cpu()).all()
```

A trajectory that opens is not yet complete: after an interrupted run, the steps that were not reached read as zeros. In a folder that was used before, they would hold the earlier run: `existsok=False` raises there.

## Mistakes to avoid

- `batch_size` holds only the dimensions that every field shares. Keep a value that the whole batch shares, such as a periodic box, in an object of its own. You can also wrap it, `box=UnbatchedTensor(box)`, with `from tensordict import UnbatchedTensor` (experimental), but only if all the objects that you stack or concatenate have the same value: the result keeps the first one, which would be the wrong box for the others. `memmap` does not take it.
- A field name that `TensorClass` already uses, such as `names` or `shape`, raises. Up to 0.16, so do `load`, `frac`, and `values`. Rename the field, or write `class Beam(TensorClass, shadow=True)`. `batch_size` is always taken.
- A list is split over the batch, or becomes a tensor. For one value that all items share, such as the names of the species, use `NonTensorData([...])`, with `from tensordict import NonTensorData`.
- `x.to(torch.float64)` also casts integer fields, such as indices and atomic numbers. Write `x.to(torch.float64, cast_filter=tensordict.is_inexact)`.
- Read a field with `x.pos` or `x.get("pos")`, not `x["pos"]`: a tensorclass is indexed along its batch dimensions.
- An in-place write to an object from `load_memmap` changes its files. Call `.clone()` first.
- `TensorClass` is a base class. The decorator is `@tensorclass`.

## References

- [Documentation](https://docs.pytorch.org/tensordict/stable/), and the [list of its pages in Markdown](https://docs.pytorch.org/tensordict/stable/llms.txt)
- [Source code and issues](https://github.com/pytorch/tensordict)
