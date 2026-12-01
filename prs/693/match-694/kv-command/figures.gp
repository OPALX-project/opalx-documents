set datafile separator ','
set encoding utf8
set border linewidth 1.2
set tics out nomirror
set grid back lc rgb '#dddddd'
set key top right opaque
set term pngcairo size 1400,850 enhanced font 'Helvetica,20'
set output '/Users/adelmann/git/opalx-documents/prs/693/match-694/kv-command/sampling-convergence.png'
set title 'KV sampler: population moment convergence (C++ fixtures, four seeds)'
set xlabel 'Number of particles N'
set ylabel 'RMS scaled covariance error'
set logscale xy
set xtics ('256' 256, '4096' 4096, '65536' 65536)
set ytics (0.005,0.01,0.02,0.05,0.1,0.2)
set xrange [180:95000]
set yrange [0.003:0.25]
plot '/Users/adelmann/git/opalx-documents/prs/693/match-694/kv-command/sampling.csv' using 1:2 with linespoints lw 2.5 pt 7 ps 1.4 lc rgb '#0072B2' title 'One MPI rank', '' using 1:3 with linespoints lw 2.5 pt 5 ps 1.4 lc rgb '#D55E00' title 'Two MPI ranks', 1.7/sqrt(x) with lines dt 2 lw 2 lc rgb '#555555' title 'N^{-1/2} reference'
set term pdfcairo enhanced color size 7,4.25 font 'Helvetica,11'
set output '/Users/adelmann/git/opalx-documents/prs/693/match-694/kv-command/sampling-convergence.pdf'
replot
unset logscale
set xtics auto
set ytics auto
set term pngcairo size 1600,750 enhanced font 'Helvetica,19'
set output '/Users/adelmann/git/opalx-documents/prs/693/match-694/kv-command/dba-one-turn-histograms.png'
set multiplot layout 1,2 title 'Native OPALX DBA: COF → KV MATCH → one turn; 1000 A, NS=16, N=256'
set xrange [-2.5:2.5]
set yrange [0:0.55]
kvpdf(x) = abs(x)<=2 ? sqrt(4-x*x)/(2*pi) : 0
set samples 500
set boxwidth 0.24
set style fill transparent solid 0.45 noborder
set ylabel 'Probability density'
set xlabel '(x - sample mean) / matched rms x'
set title 'Horizontal'
plot '/Users/adelmann/git/opalx-documents/prs/693/match-694/kv-command/histograms.csv' using 1:2 with boxes lc rgb '#0072B2' title 'Tracked sample', kvpdf(x) with lines lw 2.8 lc rgb '#111111' title 'Matched KV population'
set xlabel '(y - sample mean) / matched rms y'
set title 'Vertical'
plot '/Users/adelmann/git/opalx-documents/prs/693/match-694/kv-command/histograms.csv' using 1:3 with boxes lc rgb '#D55E00' title 'Tracked sample', kvpdf(x) with lines lw 2.8 lc rgb '#111111' title 'Matched KV population'
unset multiplot
set term pdfcairo enhanced color size 8,3.75 font 'Helvetica,10'
set output '/Users/adelmann/git/opalx-documents/prs/693/match-694/kv-command/dba-one-turn-histograms.pdf'
set multiplot layout 1,2 title 'Native OPALX DBA: COF → KV MATCH → one turn; 1000 A, NS=16, N=256'
set xlabel '(x - sample mean) / matched rms x'
set title 'Horizontal'
plot '/Users/adelmann/git/opalx-documents/prs/693/match-694/kv-command/histograms.csv' using 1:2 with boxes lc rgb '#0072B2' title 'Tracked sample', kvpdf(x) with lines lw 2.8 lc rgb '#111111' title 'Matched KV population'
set xlabel '(y - sample mean) / matched rms y'
set title 'Vertical'
plot '/Users/adelmann/git/opalx-documents/prs/693/match-694/kv-command/histograms.csv' using 1:3 with boxes lc rgb '#D55E00' title 'Tracked sample', kvpdf(x) with lines lw 2.8 lc rgb '#111111' title 'Matched KV population'
unset multiplot
