# Timing constraints for nxd0_chip (all memories on-chip, so only clk, rst, dbg_sel
# are inputs and pc, dbg_reg, gpio_out are outputs).
# ASSUMPTIONS (not measured, not from a datasheet): clock uncertainty 0.25 ns,
# clock transition 0.15 ns, input and output delays 20% of the clock period,
# input driver = sky130 inv_2, output load 0.033 pF. Change them to match a real
# board or pad ring before relying on the numbers.
set clk_port [get_ports $::env(CLOCK_PORT)]
set clk_indx [lsearch [all_inputs] $clk_port]
create_clock $clk_port -name $::env(CLOCK_PORT) -period $::env(CLOCK_PERIOD)
set_clock_uncertainty 0.25 [get_clocks $::env(CLOCK_PORT)]
set_clock_transition 0.15 [get_clocks $::env(CLOCK_PORT)]
set data_inputs [lreplace [all_inputs] $clk_indx $clk_indx]
set_input_delay  [expr $::env(CLOCK_PERIOD) * 0.2] -clock [get_clocks $::env(CLOCK_PORT)] $data_inputs
set_output_delay [expr $::env(CLOCK_PERIOD) * 0.2] -clock [get_clocks $::env(CLOCK_PORT)] [all_outputs]
set_driving_cell -lib_cell sky130_fd_sc_hd__inv_2 -pin Y $data_inputs
set_load 0.033 [all_outputs]
