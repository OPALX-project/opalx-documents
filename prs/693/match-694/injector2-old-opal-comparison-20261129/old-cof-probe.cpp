#include <fstream>
#include <iomanip>

// Calls the installed, unmodified OPAL 2022.1 ClosedOrbitFinder template.
#include "BeamlineCore/CyclotronRep.h"
#include "Utility/IpplInfo.h"
#include "Utility/Inform.h"
#include "Distribution/ClosedOrbitFinder.h"
#include <boost/numeric/odeint/stepper/runge_kutta4.hpp>
#include <fstream>
#include <iomanip>
#include <iostream>
Inform* gmsg=nullptr;
int main(int argc,char**argv){
 Ippl ippl(argc,argv);Inform msg("old-cof");gmsg=&msg;
 OpalData::getInstance()->storeInputFn("old-cof-probe.in");
 std::ofstream out("unmodified-old-cof.csv");out<<std::setprecision(17)<<"steps,converged,r30_m,pr30_mc,r0_m,pr0_mc,reported_nur,reported_nuz,average_r_m\n";
 for(unsigned n:{4320,8640,17280,34560}){
  CyclotronRep c("probe");c.setCyclotronType("RING");c.setBFieldType();c.setSymmetry(1);
  c.setFieldMapFN("/Users/adelmann/git/rings/match-test/fieldmap/injector2-ZYKL9Z.NAR");
  c.setBScale(1);c.setRfFrequ({50.637});c.setCyclHarm(10);c.setPHIinit(30);c.setFMLowE(.87);c.setFMHighE(.87);
  using RK=boost::numeric::odeint::runge_kutta4<std::vector<double>>;
  ClosedOrbitFinder<double,unsigned,RK> cof(938.27208816,1,n,&c,true,1);
  bool ok=cof.findOrbit(1e-10,100,.87,1,325,true);
  out<<n<<","<<ok;if(ok){auto r=cof.getOrbit(),pr=cof.getMomentum();auto tunes=cof.getTunes();
   out<<","<<cof.getOrbit(30)[0]<<","<<cof.getMomentum(30)[0]<<","<<r[0]<<","<<pr[0]<<","<<tunes.first<<","<<tunes.second<<","<<cof.getAverageRadius();
   if(n==34560){std::ofstream orbit("unmodified-old-cof-orbit.csv");orbit<<std::setprecision(17);for(unsigned i=0;i<n;++i)orbit<<i*Physics::two_pi/n<<","<<r[i]<<","<<pr[i]<<"\n";}
  }out<<"\n";
 }
}
