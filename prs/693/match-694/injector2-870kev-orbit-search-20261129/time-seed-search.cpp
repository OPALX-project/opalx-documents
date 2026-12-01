// External search diagnostic only. Links unmodified OPALX map reader and Newton solver.
// Cartesian RK4 supplies candidate seeds, including zero-field map holes.
// This screening callback omits native cell/support-event subdivision; only native COF/MATCH accepts an orbit.
#include "Fields/CyclotronSectorFieldMap.h"
#include "Algorithms/ClosedOrbitSolver.h"
#include "Algorithms/PartData.h"
#include "Elements/OpalBeamline.h"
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
std::unique_ptr<OneTurnMap> returnMap;
V integrate(V y){y[0]-=.392;auto value=(*returnMap)(y).coordinates;value[0]+=.392;return value;}
int main(int argc,char**argv){
 Kokkos::initialize(argc,argv);{
 grid=CyclotronSectorFieldMap::read("/Users/adelmann/git/rings/match-test/fieldmap/injector2-ZYKL9Z.NAR");if(argc>1)steps=std::stoi(argv[1]);std::string prefix=argc>2?argv[2]:"diagnostic";
 OpalBeamline line;PartData reference(1,mass,mass*std::sqrt(p2));
 ExternalFieldRayTracker tracker(line,reference,ExternalFieldRayTracker::IntegrationMethod::RK4);
 auto fields=[&](const OneTurnMap::State& ray,auto& electric,auto& magnetic){
  electric=Vector_t<double,3>(0);magnetic=Vector_t<double,3>(0);double x=ray.position[0],z=ray.position[2],y=ray.position[1],r=std::hypot(x,z),theta=std::atan2(z,x);if(theta<0)theta+=2*std::acos(-1.0);
  if(r>=grid->rmin&&r<=grid->rmin+(grid->nr-1)*grid->dr&&std::abs(y)<=.05){double u=(r-grid->rmin)/grid->dr,v=theta/grid->dtheta;auto sample=[&](int c){return grid->interpolate(grid->host,c,u,v,grid->nr,grid->nt);};double br=y*sample(1),bt=y/r*sample(2);magnetic[0]=br*x/r-bt*z/r;magnetic[1]=sample(0);magnetic[2]=br*z/r+bt*x/r;}return false;
 };
 OneTurnMap::Advance advance=[&](const auto& ray,double dt,std::vector<OneTurnMap::Step>* accepted){auto step=tracker.step(ray,dt,fields);if(accepted)accepted->push_back(step);return step.end;};
 OneTurnMap::Settings maps;maps.momentum=std::sqrt(p2);maps.dt=steps*1e-12;maps.maxPath=8;maps.maxSteps=50000;
 const double a=std::acos(-1.)/6;CoordinateSystemTrafo section(Vector_t<double,3>(.392*std::cos(a),0,.392*std::sin(a)),Quaternion(std::cos(a/2),0,std::sin(a/2),0));
 returnMap=std::make_unique<OneTurnMap>(advance,section,maps);
 ClosedOrbitSolver::Settings controls;controls.scales={1e-3,1e-4,1e-3,1e-4};controls.finiteDifferenceSteps={1e-6,1e-7,1e-6,1e-7};controls.maxIterations=30;
 std::vector<V> seeds;std::ifstream input(argc>3?argv[3]:"diagnostic-seeds.txt");V seed;while(input>>seed[0]>>seed[1]>>seed[2]>>seed[3])seeds.push_back(seed);
 std::vector<V> roots;std::ofstream csv(prefix+"-search.csv");csv<<std::setprecision(17)<<"seed_r,seed_pr,seed_y,seed_py,status,evaluations,r,pr,y,py,residual_r,residual_pr,residual_y,residual_py,radial_trace,vertical_trace\n";std::ofstream output(prefix+"-candidates.txt");output<<std::setprecision(17);auto start=std::chrono::steady_clock::now();unsigned index=0;
 for(const V& seed:seeds){auto result=ClosedOrbitSolver::solve(ClosedOrbitSolver::Map(integrate),seed,controls);for(double x:seed)csv<<x<<",";csv<<int(result.status)<<","<<result.evaluations;for(double x:result.coordinates)csv<<","<<x;for(double x:result.residual)csv<<","<<x;csv<<","<<result.matrix[0][0]+result.matrix[1][1]<<","<<result.matrix[2][2]+result.matrix[3][3]<<"\n";
 if(result.status==ClosedOrbitSolver::Status::Converged){bool distinct=true;for(const V& r:roots)if(std::abs(r[0]-result.coordinates[0])<1e-5&&std::abs(r[1]-result.coordinates[1])<1e-6&&std::abs(r[2]-result.coordinates[2])<1e-5&&std::abs(r[3]-result.coordinates[3])<1e-6)distinct=false;
 if(distinct){roots.push_back(result.coordinates);for(double x:result.coordinates)output<<x<<" ";output<<"\n";output.flush();std::cout<<std::setprecision(17)<<"CANDIDATE "<<roots.size()<<" r="<<result.coordinates[0]<<" pr="<<result.coordinates[1]<<" y="<<result.coordinates[2]<<" py="<<result.coordinates[3]<<" traces="<<result.matrix[0][0]+result.matrix[1][1]<<" "<<result.matrix[2][2]+result.matrix[3][3]<<std::endl;}}
 if(++index%25==0){csv.flush();std::cout<<"PROGRESS "<<index<<"/"<<seeds.size()<<" candidates="<<roots.size()<<" seconds="<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<std::endl;}
 }returnMap.reset();grid.reset();
 }Kokkos::finalize();
}
