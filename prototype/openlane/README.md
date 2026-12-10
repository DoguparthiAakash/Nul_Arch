# Back-end run (not yet done)
On a machine with Docker or Nix:

    pip install openlane          # or librelane
    openlane --dockerized prototype/openlane/config.json

Then record, from the run's reports: setup/hold slack at the chosen period,
core area and utilization, DRC and LVS status, power report. Only then may
the design be labelled beyond "Synthesized". Parameters (XLEN) default to 8;
set it in the config if you want the 32-bit variant.
