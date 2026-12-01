set datafile separator comma
set multiplot layout 1,2 margins 0.07,0.98,0.16,0.89 spacing 0.10,0.10
set border 3 linewidth 1.2
set tics nomirror out
set grid back lc rgb '#dddddd' linewidth 0.6
set key top left opaque nobox
set xlabel 'Azimuth [deg]'
set ylabel 'Radius [m]'
set xrange [30:390]
set yrange [0.27:0.71]
set xtics 30,60,390
set ytics 0.1
set title '(a) Closed-orbit radial excursion' offset 0,0.6
plot 'orbit-870kev.csv' every ::1 using 1:2 with lines lw 2.3 lc rgb '#0072B2' title '870 keV', \
     'orbit-2mev.csv' every ::1 using 1:2 with lines lw 2.3 lc rgb '#D55E00' title '2 MeV'
set xlabel 'Radius [m]'
set ylabel 'Median-plane field F [T]'
set xrange [0.239:0.80]
set yrange [0:2.3]
set xtics 0.3,0.1,0.8
set ytics 0.5
set key at graph 0.98,0.76 right top opaque nobox
set title '(b) Original asymmetric field map' offset 0,0.6
set object 1 rect from r870min,graph 0 to r870max,graph 1 behind fc rgb '#0072B2' fs transparent solid 0.10 noborder
set object 2 rect from r2min,graph 0 to r2max,graph 1 behind fc rgb '#D55E00' fs transparent solid 0.10 noborder
set label 1 '870 keV orbit' at ((r870min+r870max)/2),graph 0.96 center tc rgb '#0072B2' front
set label 2 '2 MeV orbit' at ((r2min+r2max)/2),graph 0.96 center tc rgb '#D55E00' front
set label 3 'local bump' at 0.27,1.65 left tc rgb '#222222'
set arrow 1 from 0.32,1.72 to 0.355,2.02 lw 1 lc rgb '#333333' head size screen 0.008,20
plot 'radial-field-profiles.csv' every ::1 using 1:5 with lines lw 2.0 lc rgb '#222222' title '0 deg', \
     'radial-field-profiles.csv' every ::1 using 1:7 with lines lw 2.0 dt 2 lc rgb '#777777' title '90 deg', \
     'radial-field-profiles.csv' every ::1 using 1:6 with lines lw 1.8 lc rgb '#009E73' title '30 deg'
unset multiplot
unset object 1
unset object 2
unset label 1
unset label 2
unset label 3
unset arrow 1
