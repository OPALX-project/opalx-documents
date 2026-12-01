set datafile separator ','
set encoding utf8
set border 3 linewidth 1.2
set tics nomirror out
set logscale x 2
set logscale y 10
set xtics (1,2,4,8,16)
set xrange [0.9:18]
set grid ytics lc rgb '#dddddd'
set key top right
set style line 1 lc rgb '#1764ab' lw 2 pt 7 ps 1.2
set style line 2 lc rgb '#bc4534' lw 2 pt 5 ps 1.2
set style line 3 lc rgb '#444444' lw 2 pt 9 ps 1.2
set xlabel ''
set ylabel 'Absolute tune difference from KV'
set yrange [3e-7:2e-3]
set format y '10^{%T}'
set title 'DBA cell: TPS Strang transport versus coasting KV, 1 kA equivalent current'
set terminal pngcairo size 1500,1100 enhanced font 'Arial,17'
set output 'dba-kv-tps-convergence.png'
set multiplot layout 2,1 margins 0.11,0.97,0.09,0.92 spacing 0.08
plot 'comparison.csv' every ::1 u 1:5 w lp ls 1 t 'Horizontal', \
     '' every ::1 u 1:6 w lp ls 2 t 'Vertical'
set title ''
set xlabel 'NS (slices per body)'
set ylabel 'Covariance change on doubling NS'
set yrange [1e-5:1e-2]
plot 'refinement.csv' every ::1 u 1:2 w lp ls 3 t 'Scaled transverse covariance norm', \
     0.002657386181233508/(x*x) w l dt 2 lw 1.8 lc rgb '#888888' t 'Second order'
unset multiplot
unset output
set terminal pdfcairo size 9in,6.5in enhanced font 'Arial,11'
set output 'dba-kv-tps-convergence.pdf'
set xlabel ''
set ylabel 'Absolute tune difference from KV'
set yrange [3e-7:2e-3]
set title 'DBA cell: TPS Strang transport versus coasting KV, 1 kA equivalent current'
set multiplot layout 2,1 margins 0.11,0.97,0.09,0.92 spacing 0.08
plot 'comparison.csv' every ::1 u 1:5 w lp ls 1 t 'Horizontal', \
     '' every ::1 u 1:6 w lp ls 2 t 'Vertical'
set title ''
set xlabel 'NS (slices per body)'
set ylabel 'Covariance change on doubling NS'
set yrange [1e-5:1e-2]
plot 'refinement.csv' every ::1 u 1:2 w lp ls 3 t 'Scaled transverse covariance norm', \
     0.002657386181233508/(x*x) w l dt 2 lw 1.8 lc rgb '#888888' t 'Second order'
unset multiplot
unset output
