# The VCO cell alone, with its wiring capacitance
gds readonly true
gds read tt_um_assaify_mssf_pll.gds
load tl_vco_v3
select top cell
extract do capacitance
extract do coupling
extract all
ext2spice hierarchy on
ext2spice subcircuit top on
ext2spice cthresh 0
ext2spice -o tl_vco_v3_c.spice
quit -noprompt
