import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import {dataset,covariance} from './analyze.mjs';
const root=path.dirname(new URL(import.meta.url).pathname);
const samples=JSON.parse(fs.readFileSync(path.join(root,'unit-summary.json'))).samples;
const one=samples.slice(0,3),two=[...new Map(samples.slice(3).map(s=>[s.n,s])).values()];
fs.writeFileSync(path.join(root,'sampling.csv'),'N,one_rank,two_ranks\n'+one.map(a=>[a.n,a.error,two.find(b=>b.n===a.n).error].join(',')).join('\n')+'\n');
const directory=path.join(root,'runs/1000-np1'),file=path.join(directory,'1000a.h5');
const m=JSON.parse(fs.readFileSync(path.join(directory,'matched.json'),'utf8'));
const q=['x','px','y','py','z','pz'].map(n=>dataset(file,n));
for(let i=0;i<q[0].length;i++){q[0][i]-=q[1][i]/q[5][i]*q[4][i];q[2][i]-=q[3][i]/q[5][i]*q[4][i];}
const stats=covariance(q),bins=20,low=-2.5,step=5/bins;
let csv='u,x_pdf,y_pdf,kv_population_pdf\n';
const cdf=u=>u<=-2?0:u>=2?1:.5+u*Math.sqrt(4-u*u)/(4*Math.PI)+Math.asin(u/2)/Math.PI;
const densityL2=[0,0];
for(let b=0;b<bins;b++){
 const u=low+(b+.5)*step;
 const counts=[0,2].map(j=>Array.from(q[j]).filter(v=>{const a=(v-stats.mean[j])/Math.sqrt(m.covariance[j][j]);return a>=low+b*step&&a<low+(b+1)*step;}).length/(q[0].length*step));
 const expected=(cdf(low+(b+1)*step)-cdf(low+b*step))/step;
 counts.forEach((v,j)=>densityL2[j]+=(v-expected)**2*step);
 csv+=[u,...counts,Math.abs(u)<=2?Math.sqrt(4-u*u)/(2*Math.PI):0].join(',')+'\n';
}
fs.writeFileSync(path.join(root,'histograms.csv'),csv);
fs.writeFileSync(path.join(root,'histogram-summary.json'),JSON.stringify({n:q[0].length,bins,binWidth:step,range:[low,low+bins*step],densityL2:densityL2.map(Math.sqrt),centering:'sample mean; scale is matched population rms',reference:'exact bin averages of KV semicircle marginal'},null,2)+'\n');
const gp=`set datafile separator ','
set encoding utf8
set border linewidth 1.2
set tics out nomirror
set grid back lc rgb '#dddddd'
set key top right opaque
set term pngcairo size 1400,850 enhanced font 'Helvetica,20'
set output '${root}/sampling-convergence.png'
set title 'KV sampler: population moment convergence (C++ fixtures, four seeds)'
set xlabel 'Number of particles N'
set ylabel 'RMS scaled covariance error'
set logscale xy
set xtics ('256' 256, '4096' 4096, '65536' 65536)
set ytics (0.005,0.01,0.02,0.05,0.1,0.2)
set xrange [180:95000]
set yrange [0.003:0.25]
plot '${root}/sampling.csv' using 1:2 with linespoints lw 2.5 pt 7 ps 1.4 lc rgb '#0072B2' title 'One MPI rank', '' using 1:3 with linespoints lw 2.5 pt 5 ps 1.4 lc rgb '#D55E00' title 'Two MPI ranks', 1.7/sqrt(x) with lines dt 2 lw 2 lc rgb '#555555' title 'N^{-1/2} reference'
set term pdfcairo enhanced color size 7,4.25 font 'Helvetica,11'
set output '${root}/sampling-convergence.pdf'
replot
unset logscale
set xtics auto
set ytics auto
set term pngcairo size 1600,750 enhanced font 'Helvetica,19'
set output '${root}/dba-one-turn-histograms.png'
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
plot '${root}/histograms.csv' using 1:2 with boxes lc rgb '#0072B2' title 'Tracked sample', kvpdf(x) with lines lw 2.8 lc rgb '#111111' title 'Matched KV population'
set xlabel '(y - sample mean) / matched rms y'
set title 'Vertical'
plot '${root}/histograms.csv' using 1:3 with boxes lc rgb '#D55E00' title 'Tracked sample', kvpdf(x) with lines lw 2.8 lc rgb '#111111' title 'Matched KV population'
unset multiplot
set term pdfcairo enhanced color size 8,3.75 font 'Helvetica,10'
set output '${root}/dba-one-turn-histograms.pdf'
set multiplot layout 1,2 title 'Native OPALX DBA: COF → KV MATCH → one turn; 1000 A, NS=16, N=256'
set xlabel '(x - sample mean) / matched rms x'
set title 'Horizontal'
plot '${root}/histograms.csv' using 1:2 with boxes lc rgb '#0072B2' title 'Tracked sample', kvpdf(x) with lines lw 2.8 lc rgb '#111111' title 'Matched KV population'
set xlabel '(y - sample mean) / matched rms y'
set title 'Vertical'
plot '${root}/histograms.csv' using 1:3 with boxes lc rgb '#D55E00' title 'Tracked sample', kvpdf(x) with lines lw 2.8 lc rgb '#111111' title 'Matched KV population'
unset multiplot
`;
fs.writeFileSync(path.join(root,'figures.gp'),gp);execFileSync('/opt/homebrew/bin/gnuplot',[path.join(root,'figures.gp')]);
