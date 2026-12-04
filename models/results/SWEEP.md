# NUL-P0/P1 model sweep

**Evidence label: Modeled (Phase 2a, pre-approval, DR-23).**

This is a relative cycle-model sweep on synthetic traces. It is not a
performance, power, area, thermal, security, or Linux result. Energy and
power columns are zero because no calibrated model exists.

- Seed: `0x5EED1000`
- Configurations: 72
- Traces: 4
- Rows: 288

## Trace suite

| Trace | Dynamic instructions |
| --- | ---: |
| `alu_independent` | 64 |
| `alu_chain` | 64 |
| `memory_mix` | 48 |
| `branchy` | 40 |

## Relative cycle range by profile and trace

| Profile | Trace | Min cycles | Max cycles | Min IPC | Max IPC |
| --- | --- | ---: | ---: | ---: | ---: |
| `P0` | `alu_chain` | 65 | 65 | 0.9846 | 0.9846 |
| `P0` | `alu_independent` | 17 | 23 | 2.7826 | 3.7647 |
| `P0` | `branchy` | 43 | 68 | 0.5882 | 0.9302 |
| `P0` | `memory_mix` | 33 | 33 | 1.4545 | 1.4545 |
| `P1` | `alu_chain` | 65 | 65 | 0.9846 | 0.9846 |
| `P1` | `alu_independent` | 12 | 17 | 3.7647 | 5.3333 |
| `P1` | `branchy` | 39 | 65 | 0.6154 | 1.0256 |
| `P1` | `memory_mix` | 23 | 25 | 1.9200 | 2.0870 |

## Limits

- No cache arrays, predictor state, TLB, coherence, or power model.
- Latencies are relative model parameters, not timing or frequency.
- A smaller cycle count is a model output, not a product claim.
- The full per-configuration data is in `sweep.csv`.
