# S08 · Developer's reading. Open after your own.

Claude, 2026-12-27, from page 13 of the archive's `paper.pdf`. An AI reading: it does **not** satisfy S08 and is here only for comparison afterwards.

| | From the figure | Against the formal rule |
| --- | --- | --- |
| T1 | NOT twice = nothing | match |
| T2 | CNOT 1→0, then the same with open control = NOT on 0 | match once the open control is written as NOT, CNOT, NOT |
| T3 | CNOT 1→0, CNOT 0→1, CNOT 1→0 = swap | match |
| T4 | Toffoli 2,1→0, then the same with wire 2 open = CNOT 1→0 | match, as T2 |
| T5 | swap 2,1; Toffoli 2,1→0; swap 2,1 = Toffoli 2,1→0 | match |
| T6 | CNOT 0→1, Toffoli 2,1→0, CNOT 0→1 = Toffoli 2,0→1, Toffoli 2,1→0, Toffoli 2,0→1 | match |
| T7 | Toffoli 3,2→1, CNOT 1→0, Toffoli 3,2→1 = Toffoli 3,2→0, CNOT 1→0 | match |

Points I would look at twice:

1. **C3.** The paper lists the top wire first, the code wire 0 first. This changes how states are written, not which function a circuit has.
2. **C7.** Parallel composition against shifting and commuting. I expect the same moves; we have no formal proof of it.
3. **D2 to D4.** The paper's displayed formula (7) is for four wires. Widths 1 to 3 are separate theorems in both systems, so the clause is covered, but by other names.
4. **D6.** `presentation₁` to `presentation₃` were neither restated in our probes nor exported to Nanoda. They rest on the ordinary builds and Lean's replay tool.
5. **D7.** The opposite group in Lean, documented by its authors.
