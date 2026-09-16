# Reasoning

What the model decided while sizing **fdda**, and why.

Read [journal.md](journal.md) top to bottom. It is written as a narrative, in
the order things were decided, so it can be followed without knowing the
framework.

Each entry names who decided:

| label | means |
| --- | --- |
| **agent** | Claude Code answered a brief; the reasoning quoted is its own |
| **heuristic** | no agent was reachable, so the built-in rules decided on the same evidence |

The briefs themselves, with the exact replies, are in `../agent/`. The numbers
behind each entry are in `../flow/`. This folder is the argument that connects
them, and nothing in the flow reads it back -- it exists to be read by a person.
