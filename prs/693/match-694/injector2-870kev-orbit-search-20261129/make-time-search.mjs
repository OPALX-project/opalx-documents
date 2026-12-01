import fs from 'node:fs';
let s=fs.readFileSync('seed-search.cpp','utf8');
s=s.replace('#include "Algorithms/ClosedOrbitSolver.h"','#include "Algorithms/ClosedOrbitSolver.h"\n#include "Algorithms/PartData.h"\n#include "Elements/OpalBeamline.h"');
const first=s.indexOf('V rhs('),last=s.indexOf('int main(');
s=s.slice(0,first)+`std::unique_ptr<OneTurnMap> returnMap;
V integrate(V y){y[0]-=.392;auto value=(*returnMap)(y).coordinates;value[0]+=.392;return value;}
`+s.slice(last);
s=s.replace('ClosedOrbitSolver::Settings controls;',`OpalBeamline line;PartData reference(1,mass,mass*std::sqrt(p2));
 ExternalFieldRayTracker tracker(line,reference,ExternalFieldRayTracker::IntegrationMethod::RK4);
 auto fields=[&](const OneTurnMap::State& ray,auto& electric,auto& magnetic){
  electric=Vector_t<double,3>(0);magnetic=Vector_t<double,3>(0);double x=ray.position[0],z=ray.position[2],y=ray.position[1],r=std::hypot(x,z),theta=std::atan2(z,x);if(theta<0)theta+=2*std::acos(-1.0);
  if(r>=grid->rmin&&r<=grid->rmin+(grid->nr-1)*grid->dr&&std::abs(y)<=.05){double u=(r-grid->rmin)/grid->dr,v=theta/grid->dtheta;auto sample=[&](int c){return grid->interpolate(grid->host,c,u,v,grid->nr,grid->nt);};double br=y*sample(1),bt=y/r*sample(2);magnetic[0]=br*x/r-bt*z/r;magnetic[1]=sample(0);magnetic[2]=br*z/r+bt*x/r;}return false;
 };
 OneTurnMap::Advance advance=[&](const auto& ray,double dt,std::vector<OneTurnMap::Step>* accepted){auto step=tracker.step(ray,dt,fields);if(accepted)accepted->push_back(step);return step.end;};
 OneTurnMap::Settings maps;maps.momentum=std::sqrt(p2);maps.dt=steps*1e-12;maps.maxPath=8;maps.maxSteps=50000;
 const double a=std::acos(-1.)/6;CoordinateSystemTrafo section(Vector_t<double,3>(.392*std::cos(a),0,.392*std::sin(a)),Quaternion(std::cos(a/2),0,std::sin(a/2),0));
 returnMap=std::make_unique<OneTurnMap>(advance,section,maps);
 ClosedOrbitSolver::Settings controls;`);
s=s.replace('}grid.reset();','}returnMap.reset();grid.reset();');
s=s.replace('// Fixed-azimuth RK4 supplies candidate seeds; only native COF/MATCH accepts an orbit.','// Cartesian RK4 supplies candidate seeds, including zero-field map holes.\n// This screening callback omits native cell/support-event subdivision; only native COF/MATCH accepts an orbit.');
fs.writeFileSync('time-seed-search.cpp',s);
