load 'plot-ranges.gp'
set terminal pngcairo size 2000,1000 enhanced font 'Helvetica,20'
set output 'field-regions.png'
load 'plot-body.gp'
set output
set terminal pdfcairo size 11in,5.5in enhanced font 'Helvetica,12'
set output 'field-regions.pdf'
load 'plot-body.gp'
set output
