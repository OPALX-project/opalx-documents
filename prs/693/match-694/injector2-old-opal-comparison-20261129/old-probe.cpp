// Standalone comparison diagnostic; links the unmodified OPAL 2022.1 library.
#include "BeamlineCore/CyclotronRep.h"
#include "Utility/IpplInfo.h"
#include "Utility/Inform.h"
#include "Physics/Physics.h"
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
Inform* gmsg=nullptr;
using State=std::array<double,14>;
constexpr double massGeV=.93827208816, ekinGeV=.00087;
const double p2=(ekinGeV/massGeV)*(2+ekinGeV/massGeV), k=299792458.0/(massGeV*1e9);
void rhs(CyclotronRep& c,const State& y,State& f,double theta) {
 const double r=y[0],pr=y[1],pt=std::sqrt(p2-pr*pr);
 if(!std::isfinite(pt)||r<.239||r>3.799)throw std::runtime_error("orbit outside domain");
 double fr,ft,b;c.apply(r,0,theta,fr,ft,b);fr*=.1;ft*=.1;b*=.1;
 double brp,brr,btp,btr,bp,bm;
 c.apply(r+1e-8,0,theta,brp,btp,bp);c.apply(r-1e-8,0,theta,brr,btr,bm);
 const double df=.1*(bp-bm)/2e-8;
 f[0]=r*pr/pt;f[1]=pt-k*r*b;
 for(int mode=0;mode<3;++mode) {
  const bool vertical=mode==2;
  const double a=vertical?0:pr/pt, b01=vertical?r/pt:r*p2/(pt*pt*pt);
  const double c10=vertical?k*(r*fr-pr/pt*ft):-k*(b+r*(mode==0?fr:df));
  const double d=vertical?0:-pr/pt;
  const int j=2+4*mode;
  f[j]=a*y[j]+b01*y[j+2];f[j+1]=a*y[j+1]+b01*y[j+3];
  f[j+2]=c10*y[j]+d*y[j+2];f[j+3]=c10*y[j+1]+d*y[j+3];
 }
}
State initial(double r,double pr){State y{};y[0]=r;y[1]=pr;for(int i=2;i<14;i+=4)y[i]=y[i+3]=1;return y;}
State integrate(CyclotronRep&c,State y,int n,double start,double span,std::ofstream* orbit=nullptr){
 const double h=span/n;State a,b,d,e,v;
 for(int i=0;i<n;++i){double t=start+i*h;if(orbit&&i%8==0)*orbit<<std::setprecision(17)<<t<<","<<y[0]<<","<<y[1]<<"\n";
 rhs(c,y,a,t);for(int j=0;j<14;++j)v[j]=y[j]+h/2*a[j];rhs(c,v,b,t+h/2);
 for(int j=0;j<14;++j)v[j]=y[j]+h/2*b[j];rhs(c,v,d,t+h/2);
 for(int j=0;j<14;++j)v[j]=y[j]+h*d[j];rhs(c,v,e,t+h);
 for(int j=0;j<14;++j)y[j]+=h/6*(a[j]+2*b[j]+2*d[j]+e[j]);
 }return y;
}
int main(int argc,char**argv){
 Ippl ippl(argc,argv);Inform msg("probe");gmsg=&msg;
 CyclotronRep c("probe");c.setCyclotronType("RING");c.setBFieldType();c.setSymmetry(1);
 c.setFieldMapFN("/Users/adelmann/git/rings/match-test/fieldmap/injector2-ZYKL9Z.NAR");
 c.setBScale(1);c.setRfFrequ({50.637});c.setCyclHarm(10);c.read(1);
 std::ifstream in("points.csv");std::ofstream fields("old-fields.csv");fields<<std::setprecision(17);
 double r,t;while(in>>r>>t){double fr,ft,b;c.apply(r,0,t,fr,ft,b);fields<<r<<","<<t<<","<<.1*b<<","<<.1*fr<<","<<.1*ft<<"\n";}
 const double start=Physics::pi/6;
 std::ofstream result("old-optics.csv");result<<std::setprecision(17)<<"steps,r_m,pr_mc,closure_r,closure_pr,legacy_m11,legacy_m12,legacy_m21,legacy_m22,bilinear_m11,bilinear_m12,bilinear_m21,bilinear_m22,vertical_m11,vertical_m12,vertical_m21,vertical_m22\n";
 for(int n:{4320,8640,17280,34560,69120}) {
  double r=.30661397102058774,pr=-.0022481098356587383;
  for(int it=0;it<8;++it){auto y=integrate(c,initial(r,pr),n,start,Physics::two_pi);double a=y[6]-1,b=y[7],cc=y[8],d=y[9]-1,dr=y[0]-r,dp=y[1]-pr,det=a*d-b*cc;
   if(std::abs(dr)<1e-13&&std::abs(dp)<1e-14)break;r-=(d*dr-b*dp)/det;pr-=(-cc*dr+a*dp)/det;
  }
  std::ofstream orbit;if(n==69120)orbit.open("old-orbit.csv");auto y=integrate(c,initial(r,pr),n,start,Physics::two_pi,orbit.is_open()?&orbit:nullptr);
  result<<n<<","<<r<<","<<pr<<","<<y[0]-r<<","<<y[1]-pr;for(int j=2;j<14;++j)result<<","<<y[j];result<<"\n";
  auto at0=integrate(c,initial(r,pr),n*11/12,start,Physics::two_pi-start);
  std::cout<<std::setprecision(17)<<"ORBIT "<<n<<" "<<r<<" "<<pr<<" theta0 "<<at0[0]<<" "<<at0[1]<<"\n";
 }
}
