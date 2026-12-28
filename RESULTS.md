# Recorded transient simulation

ngspice 44.2; 10 Hz sinusoidal synthetic stimulus; nominal 5 V supply.

| Operating regime | Input Vpp | Filtered Vpp | Output Vpp | Measured simulated gain |
|---|---:|---:|---:|---:|
| Small input / high gain | 0.008 V | 0.007764 V | 0.372494 V | 47.977 V/V |
| Larger input / low gain | 0.070 V | 0.067941 V | 0.717380 V | 10.559 V/V |

Both simulated gain regions met the configured acceptance ranges; the high-input output stayed within the illustrative model's rail swing. Modeled quiescent power was 3.5 mW, from the assumed 0.7 mA current source, not a measured LM358 result. Reproduce with `python scripts/simulate.py --plot`. The simulator generates waveform and metrics locally.
