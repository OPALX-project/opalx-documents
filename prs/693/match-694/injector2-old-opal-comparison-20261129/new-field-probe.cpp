#include "Fields/CyclotronSectorFieldMap.h"
#include <fstream>
#include <cmath>
#include <iomanip>
#include <iostream>
int main(int argc,char**argv) {
 Kokkos::initialize(argc,argv); {
 auto m=CyclotronSectorFieldMap::read("/Users/adelmann/git/rings/match-test/fieldmap/injector2-ZYKL9Z.NAR");
 std::ifstream in("points.csv");std::ofstream out("new-fields.csv");out<<std::setprecision(17);
 double r,t;while(in>>r>>t) {out<<r<<","<<t;for(int c=0;c<3;++c)out<<","<<m->interpolate(m->host,c,(r-m->rmin)/m->dr,t/m->dtheta,m->nr,m->nt);out<<"\n";}
 std::ifstream orbit("old-orbit.csv");std::ofstream grad("orbit-gradients.csv");grad<<std::setprecision(17)<<"theta_rad,r_m,F_T,Fr_table_T_per_m,Fr_bilinear_T_per_m\n";double pr;char comma;while(orbit>>t>>comma>>r>>comma>>pr){double theta=std::fmod(t,2*std::acos(-1.0)),u=(r-m->rmin)/m->dr,v=theta/m->dtheta;auto cell=m->interpolationCell(u,v,m->nr,m->nt);int i=cell[0],j=cell[1];double b=v-j,df=((1-b)*(m->host(i+1,j,0)-m->host(i,j,0))+b*(m->host(i+1,j+1,0)-m->host(i,j+1,0)))/m->dr;grad<<t<<","<<r<<","<<m->interpolate(m->host,0,u,v,m->nr,m->nt)<<","<<m->interpolate(m->host,1,u,v,m->nr,m->nt)<<","<<df<<"\n";}
 } Kokkos::finalize();
}
