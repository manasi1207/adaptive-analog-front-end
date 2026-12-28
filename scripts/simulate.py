"""Run ngspice transient simulation and quantify steady-state adaptive gain."""
from pathlib import Path
import argparse, subprocess, json
import numpy as np

ROOT=Path(__file__).resolve().parents[1]

def peak_to_peak(time,signal,lo,hi):
    samples=signal[(time>=lo)&(time<=hi)]
    if len(samples)<10:raise ValueError("Analysis window has too few points")
    return float(np.ptp(samples))

def analyze(path):
    data=np.loadtxt(path,skiprows=1)
    # wr_singlescale: time, input, filt, out, env, supply current
    if data.ndim!=2 or data.shape[1]!=6: raise ValueError(f"Unexpected waveform shape {data.shape}")
    t,raw,filt,out,env,current=data.T
    stats={}
    for key,lo,hi in [('low_input',1.2,1.8),('high_input',3.1,3.8)]:
        inp=peak_to_peak(t,raw,lo,hi)
        fil=peak_to_peak(t,filt,lo,hi)
        op=peak_to_peak(t,out,lo,hi)
        mask=(t>=lo)&(t<=hi)
        stats[key]={"input_vpp":round(inp,6),"filtered_vpp":round(fil,6),"output_vpp":round(op,6),
                    "effective_amp_gain":round(op/fil,3),"envelope_mean_v":round(float(env[mask].mean()),6),
                    "min_output_v":round(float(out[mask].min()),6),"max_output_v":round(float(out[mask].max()),6)}
    stats["modeled_quiescent_power_mw"]=round(float((-current[t>=1]*5).mean()*1000),4)
    # Check expected switched gain and simulated swing. This does not verify a physical LM358.
    assert 42 < stats["low_input"]["effective_amp_gain"] < 53
    assert 8 < stats["high_input"]["effective_amp_gain"] < 14
    assert stats["high_input"]["effective_amp_gain"] < stats["low_input"]["effective_amp_gain"]
    assert stats["high_input"]["min_output_v"] > 0.02 and stats["high_input"]["max_output_v"] < 3.5
    return stats

def run(executable, plot=False):
    build=ROOT/"build";build.mkdir(exist_ok=True)
    source=(ROOT/"spice/afe.cir").read_text()
    # No absolute paths or simulator-specific commands in the base SPICE file.
    block="""\n.control
set wr_singlescale
set wr_vecnames
run
wrdata waveform.dat v(input) v(filt) v(out) v(env) i(VDD)
quit
.endc
.end
"""
    deck=build/"run.cir";deck.write_text(source.rsplit(".end",1)[0]+block)
    p=subprocess.run([executable,"-b",str(deck)],cwd=build,text=True,capture_output=True)
    (build/"ngspice.log").write_text(p.stdout+"\n"+p.stderr)
    if p.returncode:raise RuntimeError(p.stdout+p.stderr)
    metrics=analyze(build/"waveform.dat")
    (build/"metrics.json").write_text(json.dumps(metrics,indent=2)+"\n")
    if plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        t,raw,filt,out,env,current=np.loadtxt(build/"waveform.dat",skiprows=1).T
        fig,ax=plt.subplots(3,1,figsize=(10,7),sharex=True,layout="constrained")
        colors=["#245f82","#32764f","#a76a25"]
        ax[0].plot(t,1000*(raw-1.25),label="Input",color=colors[0]);ax[0].plot(t,1000*(filt-1.25),label="Filtered",alpha=.65);ax[0].set_ylabel("mV about bias");ax[0].legend()
        ax[1].plot(t,out,color=colors[1]);ax[1].set_ylabel("Output (V)")
        ax[2].plot(t,env*1000,color=colors[2]);ax[2].axhline(12,ls="--");ax[2].axhline(8,ls="--");ax[2].set_ylabel("Envelope (mV)");ax[2].set_xlabel("Time (s)")
        for a in ax:a.axvline(2,color="#777",ls=":");a.grid(alpha=.2)
        fig.savefig(build/"waveform.png",dpi=160);plt.close(fig)
    print(json.dumps(metrics,indent=2))
    print("PASS: adaptive gain and modeled swing checks")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--ngspice",default="ngspice");p.add_argument("--plot",action="store_true")
    a=p.parse_args();run(a.ngspice,a.plot)
