# Binomial and trinomial trees for American options

Two lattices, early exercise, and a measured rate of convergence.

Time: 4 hours. Lessons: no-arbitrage, american-trees.

1. **Binomial, European.** Test against the formula and against parity, which must hold exactly on any tree.
2. **Early exercise.** Compare holding with exercising at every node.
3. **Trinomial.** A second lattice, a second opinion.
4. **Exercise boundary.** The answer to "when should I exercise?" is a curve.

Write in `tree_pricer.py`. Test with `pytest -x`. When everything passes, run `python benchmark.py`. The folder `solution` holds a reference: open it last.
