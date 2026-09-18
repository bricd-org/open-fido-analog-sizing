# Documents

Project documentation. Two documents, split by the question they answer.

| Document | Answers |
| --- | --- |
| [workflow.md](workflow.md) | **How do I use this?** Set the environment up, draw a circuit, configure it, run it, review the results, search for sizes. Each step points at the README that covers it in full. |
| [framework.md](framework.md) | **How does it work?** The host ↔ container bridge, the netlist → simulate → measure round trip, the `analog_sizing` package and its API, the `asz` CLI, units and plots, portability, configuration, and the sky130 netlist rules. |

The detail for each kind of *user content* lives beside the content itself:

* [../topologies/README.md](../topologies/README.md) — circuits, symbols and
  `config.yaml`
* [../testbenches/README.md](../testbenches/README.md) — measurement setups and
  the DUT placeholder symbols
* [../results/README.md](../results/README.md) — what a run produces
* [../src/README.md](../src/README.md) — the package source and sizing configs
