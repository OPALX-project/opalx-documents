// External search diagnostic only. Links unmodified OPALX map reader and Newton solver.
// Fixed-azimuth RK4 supplies candidate seeds; only native COF/MATCH accepts an orbit.
#include "Fields/CyclotronSectorFieldMap.h"
#include "Algorithms/ClosedOrbitSolver.h"
#include "Utilities/OpalException.h"
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>
using V=OneTurnMap::Coordinates;
const double mass=938272088.16,energy=870000.,p2=(energy/mass)*(2+energy/mass),k=299792458./mass;
std::shared_ptr<const CyclotronSectorFieldMap> grid;
int steps=2160;
V rhs(const V& y,double angle){
 double r=y[0],pr=y[1],z=y[2],pz=y[3],pt2=p2-pr*pr-pz*pz;
 if(!(r>=grid->rmin&&r<=grid->rmin+(grid->nr-1)*grid->dr&&pt2>0&&std::abs(z)<=.05))throw OpalException("seed-search","Outside field/forward-azimuth domain");
 double theta=std::fmod(angle,2*std::acos(-1.0)),u=(r-grid->rmin)/grid->dr,v=theta/grid->dtheta;
 auto sample=[&](int channel){return grid->interpolate(grid->host,channel,u,v,grid->nr,grid->nt);};
 const double b=sample(0),fr=sample(1),ft=sample(2),pt=std::sqrt(pt2);
 return {r*pr/pt,pt-k*r*b+k*pz*z*ft/pt,r*pz/pt,k*z*(r*fr-pr/pt*ft)};
}
V integrate(V y){const double start=std::acos(-1.0)/6,h=2*std::acos(-1.0)/steps;double length=0;
 for(int i=0;i<steps;++i){double t=start+i*h;auto a=rhs(y,t);V v;for(int j=0;j<4;++j)v[j]=y[j]+h/2*a[j];auto b=rhs(v,t+h/2);for(int j=0;j<4;++j)v[j]=y[j]+h/2*b[j];auto c=rhs(v,t+h/2);for(int j=0;j<4;++j)v[j]=y[j]+h*c[j];auto d=rhs(v,t+h);for(int j=0;j<4;++j)y[j]+=h/6*(a[j]+2*b[j]+2*c[j]+d[j]);length+=h*std::sqrt(a[0]*a[0]+a[2]*a[2]+y[0]*y[0]);if(length>8)throw OpalException("seed-search","Path exceeds unchanged 8m budget");}
 return y;
}
int main(int argc,char**argv){
 Kokkos::initialize(argc,argv);{
 grid=CyclotronSectorFieldMap::read("/Users/adelmann/git/rings/match-test/fieldmap/injector2-ZYKL9Z.NAR");if(argc>1)steps=std::stoi(argv[1]);std::string prefix=argc>2?argv[2]:"diagnostic";
 ClosedOrbitSolver::Settings controls;controls.scales={1e-3,1e-4,1e-3,1e-4};controls.finiteDifferenceSteps={1e-6,1e-7,1e-6,1e-7};controls.maxIterations=30;
 std::vector<V> seeds;std::ifstream input(argc>3?argv[3]:"diagnostic-seeds.txt");V seed;while(input>>seed[0]>>seed[1]>>seed[2]>>seed[3])seeds.push_back(seed);
 std::vector<V> roots;std::ofstream csv(prefix+"-search.csv");csv<<std::setprecision(17)<<"seed_r,seed_pr,seed_y,seed_py,status,evaluations,r,pr,y,py,residual_r,residual_pr,residual_y,residual_py,radial_trace,vertical_trace\n";std::ofstream output(prefix+"-candidates.txt");output<<std::setprecision(17);auto start=std::chrono::steady_clock::now();unsigned index=0;
 for(const V& seed:seeds){auto result=ClosedOrbitSolver::solve(ClosedOrbitSolver::Map(integrate),seed,controls);for(double x:seed)csv<<x<<",";csv<<int(result.status)<<","<<result.evaluations;for(double x:result.coordinates)csv<<","<<x;for(double x:result.residual)csv<<","<<x;csv<<","<<result.matrix[0][0]+result.matrix[1][1]<<","<<result.matrix[2][2]+result.matrix[3][3]<<"\n";
 if(result.status==ClosedOrbitSolver::Status::Converged){bool distinct=true;for(const V& r:roots)if(std::abs(r[0]-result.coordinates[0])<1e-5&&std::abs(r[1]-result.coordinates[1])<1e-6&&std::abs(r[2]-result.coordinates[2])<1e-5&&std::abs(r[3]-result.coordinates[3])<1e-6)distinct=false;
 if(distinct){roots.push_back(result.coordinates);for(double x:result.coordinates)output<<x<<" ";output<<"\n";output.flush();std::cout<<std::setprecision(17)<<"CANDIDATE "<<roots.size()<<" r="<<result.coordinates[0]<<" pr="<<result.coordinates[1]<<" y="<<result.coordinates[2]<<" py="<<result.coordinates[3]<<" traces="<<result.matrix[0][0]+result.matrix[1][1]<<" "<<result.matrix[2][2]+result.matrix[3][3]<<std::endl;}}
 if(++index%25==0){csv.flush();std::cout<<"PROGRESS "<<index<<"/"<<seeds.size()<<" candidates="<<roots.size()<<" seconds="<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<std::endl;}
 }grid.reset();
 }Kokkos::finalize();
}
