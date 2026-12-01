// Diagnostic orbit sampling from native COF seeds; no field modification.
#include "Fields/CyclotronSectorFieldMap.h"
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
int main(int argc,char**argv){Kokkos::initialize(argc,argv);{
 auto m=CyclotronSectorFieldMap::read("/Users/adelmann/git/rings/match-test/fieldmap/injector2-ZYKL9Z.NAR");
 const double pi=std::acos(-1.),mass=938272088.16,k=299792458./mass;std::ofstream profiles("radial-field-profiles.csv");profiles<<std::setprecision(17)<<"r_m,mean_F_T,min_F_T,max_F_T,F_0_T,F_30_T,F_90_T,F_180_T,F_270_T\n";
 for(int i=0;i<=660;++i){double r=.239+.001*i,u=(r-m->rmin)/m->dr,sum=0,lo=1e99,hi=-1e99;for(int j=0;j<m->nt;++j){double b=m->interpolate(m->host,0,u,j,m->nr,m->nt);sum+=b;lo=std::min(lo,b);hi=std::max(hi,b);}profiles<<r<<","<<sum/m->nt<<","<<lo<<","<<hi;for(double theta:{0.,pi/6,pi/2,pi,3*pi/2})profiles<<","<<m->interpolate(m->host,0,u,theta/m->dtheta,m->nr,m->nt);profiles<<"\n";}
 std::ofstream meta("orbit-field-summary.csv");meta<<std::setprecision(17)<<"energy_MeV,min_r_m,max_r_m,min_F_T,max_F_T,max_abs_Fr_T_per_m,closure_r_m,closure_pr_mc,path_m\n";
 const std::array<std::array<double,3>,2> cases{{{.87,.30661397102058774,-.0022481098356587383},{2.,.5489465871330982,-.012637342780657156}}};
 for(auto c:cases){const double p2=c[0]*1e6/mass*(2+c[0]*1e6/mass);using V=std::array<double,2>;V y{c[1],c[2]};auto rhs=[&](V v,double theta){double u=(v[0]-m->rmin)/m->dr,t=std::fmod(theta,2*pi)/m->dtheta,pt2=p2-v[1]*v[1];if(!(u>=0&&u<m->nr-1&&pt2>0))throw std::runtime_error("Outside diagnostic azimuth domain");double b=m->interpolate(m->host,0,u,t,m->nr,m->nt),pt=std::sqrt(pt2);return V{v[0]*v[1]/pt,pt-k*v[0]*b};};
  const int n=69120;const double h=2*pi/n;double minr=1e99,maxr=0,minb=1e99,maxb=-1e99,maxfr=0,path=0;std::ofstream out(c[0]<1?"orbit-870kev.csv":"orbit-2mev.csv");out<<std::setprecision(17)<<"azimuth_deg,r_m,pr_mc,F_T,Fr_T_per_m\n";
  for(int i=0;i<n;++i){double theta=pi/6+i*h,u=(y[0]-m->rmin)/m->dr,t=std::fmod(theta,2*pi)/m->dtheta,b=m->interpolate(m->host,0,u,t,m->nr,m->nt),fr=m->interpolate(m->host,1,u,t,m->nr,m->nt);minr=std::min(minr,y[0]);maxr=std::max(maxr,y[0]);minb=std::min(minb,b);maxb=std::max(maxb,b);maxfr=std::max(maxfr,std::abs(fr));if(i%8==0)out<<theta*180/pi<<","<<y[0]<<","<<y[1]<<","<<b<<","<<fr<<"\n";
   auto a=rhs(y,theta),bb=rhs({y[0]+h/2*a[0],y[1]+h/2*a[1]},theta+h/2),cc=rhs({y[0]+h/2*bb[0],y[1]+h/2*bb[1]},theta+h/2),d=rhs({y[0]+h*cc[0],y[1]+h*cc[1]},theta+h);path+=h*std::hypot(y[0],a[0]);for(int j=0;j<2;++j)y[j]+=h/6*(a[j]+2*bb[j]+2*cc[j]+d[j]);
  }meta<<c[0]<<","<<minr<<","<<maxr<<","<<minb<<","<<maxb<<","<<maxfr<<","<<y[0]-c[1]<<","<<y[1]-c[2]<<","<<path<<"\n";
 }
 }Kokkos::finalize();}
