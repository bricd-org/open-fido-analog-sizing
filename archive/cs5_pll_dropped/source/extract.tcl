# Extract the PLL's transistor netlist from its GDS (sky130A), hierarchy kept
gds readonly true
gds read tt_um_assaify_mssf_pll.gds
puts "CELLS: [cellname list allcells]"
load tt_um_assaify_mssf_pll
select top cell
extract no all
extract do local
extract unique
extract all
ext2spice lvs
ext2spice cthresh infinite
ext2spice -o tt_um_assaify_mssf_pll.spice
quit -noprompt
