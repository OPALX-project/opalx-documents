set datafile separator ','
set encoding utf8
set border 3 linewidth 1.2
set tics nomirror out
set logscale x 2
set logscale y 10
set xrange [1.8:36]
set xtics (2,4,8,16,32)
set grid ytics lc rgb '#dddddd'
set key top right
set format y '10^{%T}'
set style line 1 lc rgb '#1764ab' lw 2 pt 7 ps 1.1
set style line 2 lc rgb '#bc4534' lw 2 pt 5 ps 1.1
set style line 3 lc rgb '#333333' lw 2 pt 9 ps 1.1
set terminal pngcairo size 1500,1100 enhanced font 'Arial,17'
set output 'transverse-kv-matching.png'
set multiplot layout 2,1 margins 0.11,0.97,0.09,0.91 spacing 0.08
set title 'DBA self-consistent coasting-KV match, 1 kA, fixed normalized emittances'
set xlabel ''
set ylabel 'Scaled covariance difference from KV'
set yrange [5e-7:1e-3]
plot 'convergence.csv' every ::1 u 1:5 w lp ls 3 t 'Matched covariance', \
     .001212/(x*x) w l lc rgb '#888888' lw 1.5 dt 2 t 'Second order'
set title ''
set xlabel 'NS (slices per body)'
set ylabel 'Absolute tune difference from KV'
set yrange [7e-8:4e-4]
plot 'convergence.csv' every ::1 u 1:8 w lp ls 1 t 'Horizontal', \
     '' every ::1 u 1:9 w lp ls 2 t 'Vertical'
unset multiplot
unset output
set terminal pdfcairo size 9in,6.5in enhanced font 'Arial,11'
set output 'transverse-kv-matching.pdf'
set multiplot layout 2,1 margins 0.11,0.97,0.09,0.91 spacing 0.08
set title 'DBA self-consistent coasting-KV match, 1 kA, fixed normalized emittances'
set xlabel ''
set ylabel 'Scaled covariance difference from KV'
set yrange [5e-7:1e-3]
plot 'convergence.csv' every ::1 u 1:5 w lp ls 3 t 'Matched covariance', \
     .001212/(x*x) w l lc rgb '#888888' lw 1.5 dt 2 t 'Second order'
set title ''
set xlabel 'NS (slices per body)'
set ylabel 'Absolute tune difference from KV'
set yrange [7e-8:4e-4]
plot 'convergence.csv' every ::1 u 1:8 w lp ls 1 t 'Horizontal', \
     '' every ::1 u 1:9 w lp ls 2 t 'Vertical'
unset multiplot
unset output
