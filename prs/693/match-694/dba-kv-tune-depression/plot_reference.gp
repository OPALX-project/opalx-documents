set datafile separator ','
set encoding utf8
set border 3 linewidth 1.2
set tics nomirror out
set grid ytics lc rgb '#dddddd'
set key top right samplen 2
set style line 1 lc rgb '#1764ab' lw 2.5
set style line 2 lc rgb '#bc4534' lw 2.5
set style line 3 lc rgb '#404040' lw 2
set xrange [0:10]
set xlabel ''
set ylabel 'Tune ratio  Q(I) / Q(0)'
set yrange [0:1.06]
set title 'DBA: classical coasting-KV reference, 250 MeV electrons'
set terminal pngcairo size 1500,1000 enhanced font 'Arial,18'
set output 'dba-kv-tune-depression.png'
set multiplot layout 2,1 margins 0.1,0.97,0.1,0.91 spacing 0.07
plot 'reference-2p5mm.csv' every ::1 u ($1/1000):5 w l ls 1 t 'Horizontal', \
     '' every ::1 u ($1/1000):6 w l ls 2 t 'Vertical'
set title ''
set xlabel 'Current magnitude (kA)'
set ylabel 'Envelope spectral radius / cell'
set yrange [0.999:1.05]
set key top left
plot 'reference-2p5mm.csv' every ::1 u ($1/1000):7 w l ls 3 t 'Collective envelope mode', \
     1 w l lc rgb '#888888' dt 2 lw 1 notitle
unset multiplot
unset output
set terminal pdfcairo size 8.5in,6in enhanced font 'Arial,11'
set output 'dba-kv-tune-depression.pdf'
set ylabel 'Tune ratio  Q(I) / Q(0)'
set yrange [0:1.06]
set key top right
set title 'DBA: classical coasting-KV reference, 250 MeV electrons'
set xlabel ''
set multiplot layout 2,1 margins 0.1,0.97,0.1,0.91 spacing 0.07
plot 'reference-2p5mm.csv' every ::1 u ($1/1000):5 w l ls 1 t 'Horizontal', \
     '' every ::1 u ($1/1000):6 w l ls 2 t 'Vertical'
set title ''
set xlabel 'Current magnitude (kA)'
set ylabel 'Envelope spectral radius / cell'
set yrange [0.999:1.05]
set key top left
plot 'reference-2p5mm.csv' every ::1 u ($1/1000):7 w l ls 3 t 'Collective envelope mode', \
     1 w l lc rgb '#888888' dt 2 lw 1 notitle
unset multiplot
unset output
