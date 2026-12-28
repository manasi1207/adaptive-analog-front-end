# Adaptive Analog Front End
Educational circuit-level simulation of AC-coupled, band-limited, automatically adjusted amplification for small, synthetic biomedical-like signals. It is a reconstructed design based on the ECE portfolio concept, not a vendor-validated medical circuit.

## Block diagram

```mermaid
flowchart LR
  A[Synthetic small signal] --> B[High-pass and bias]
  B --> C[Unity buffer]
  C --> D[Low-pass]
  D --> E[Adaptive non-inverting stage]
  D --> F[Rectifier and envelope]
  F --> G[Hysteretic gain switch]
  G --> E
  E --> H[Simulated output]
```

## Architecture
Synthetic signal → AC coupling / 0.48 Hz high-pass → unity buffer → 40.8 Hz low-pass → adaptive non-inverting gain → output.
A rectified, low-pass-smoothed envelope controls a hysteretic switch across a feedback branch.

| Block | Nominal components / settings |
|---|---|
| High-pass | 1 µF, 330 kΩ |
| Low-pass | 3.9 kΩ, 1 µF |
| High gain | 1 + 470k/10k = 48 V/V |
| Low gain | 1 + (470k ‖ 120k)/10k ≈ 10.56 V/V |
| Envelope | 100 kΩ, 1.5 µF; nominal switch thresholds 8/12 mV |
| Supply | 5 V; ideal 1.25 V reference; nominal illustrative 0.7 mA total quiescent budget |

The behavioral dual-op-amp model approximates LM358-like gain, dominant-pole bandwidth and positive-rail output headroom. It does **not** substitute for the manufacturer's LM358 model (noise, slew rate, common-mode limitations, tolerances and actual supply current are not validated). The illustrative current source estimates only an assumed quiescent power budget.

## Reproduce
Open `spice/afe.cir` as a SPICE netlist in LTspice or use ngspice plus Python:
```sh
pip install -r requirements.txt
python scripts/simulate.py --plot
```
The runner regenerates a netlist with ngspice controls, stores waveform data, plots and measured simulation metrics in `build/`, and checks gain switching and modeled rail swing.
The supplied netlist was verified in ngspice; LTspice import is provided but not tested here. Change the stimulus, feedback resistors or thresholds to explore gain and bandwidth.

## Safety and limitations
**Synthetic-signal simulation only.** Do not connect this circuit to a person's body or use it for diagnosis. Biomedical hardware requires qualified design and safety review, electrical isolation, certified equipment and independent characterization. No physical measurements or medical performance claims are included.

## Interview discussion
Explain the RC corner frequency (1/2πRC), DC biasing, buffering and gain, negative feedback, hysteresis, envelope time constant, saturation, gain-versus-dynamic-range trade-offs, and why a behavioral model cannot establish clinical or hardware safety.

See [RESULTS.md](RESULTS.md) for the recorded verification checks.
