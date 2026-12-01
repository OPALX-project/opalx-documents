// Independent classical 2D coasting-KV reference for rings/match-test/dba.
// No OPALX implementation is linked. This diagnostic does not implement 3D MATCH.
// SI units; geometric RMS emittances; free space; zero momentum spread.
#include <algorithm>
#include <array>
#include <cmath>
#include <complex>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numbers>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
constexpr double pi = std::numbers::pi;
constexpr double c = 299792458.0;
constexpr double epsilon0 = 8.8541878128e-12;
constexpr double massEV = 510998.950;
constexpr double momentumEV = 250510478.1131461;
constexpr double bg = momentumEV / massEV;
constexpr double rmsEmittanceX = 2e-6 / bg;
constexpr double rmsEmittanceY = 7e-6 / bg;
constexpr double radiusScale = 1e-4; // One common scale preserves envelope symplecticity.
constexpr int cells = 6;
const double gamma0 = std::sqrt(1 + bg * bg);
const double beta0 = bg / gamma0;
const double alfvenCurrent = 4 * pi * epsilon0 * massEV * c;
// Equivalently I_A = 4*pi*epsilon_0*(m*c^2/e)*c, in amperes.
const double perveancePerAmp = 2 / (alfvenCurrent * bg * bg * bg);

struct Element { const char* name; double length, kx, ky; };
const std::vector<Element> lattice = {
    {"B1", pi / 3, .25, 0}, {"D1", 1, 0, 0}, {"Q", .2, -2.84, 2.84},
    {"D2", 1, 0, 0}, {"B2", pi / 3, .25, 0}};
const double period = 2 * pi / 3 + 2.2;
using Matrix2 = std::array<double, 4>;
using Matrix4 = std::array<double, 16>;
using Envelope = std::array<double, 4>;
// Envelope [X, X', Y, Y']/radiusScale; its 4x4 variational matrix;
// x and y particle 2x2 matrices; two integrated particle phases.
using State = std::array<double, 30>;

void check(bool condition, const std::string& message) {
    if (!condition) throw std::runtime_error(message);
}

Matrix2 multiply(const Matrix2& a, const Matrix2& b) {
    return {a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3],
            a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3]};
}

Matrix2 hardEdge(double k, double length) {
    if (k == 0) return {1, length, 0, 1};
    const double w = std::sqrt(std::abs(k));
    const double a = k > 0 ? std::cos(w*length) : std::cosh(w*length);
    const double b = (k > 0 ? std::sin(w*length) : std::sinh(w*length)) / w;
    return {a, b, -k*b, a};
}

Matrix2 bareCell(bool horizontal) {
    Matrix2 m{1,0,0,1};
    for (const auto& e : lattice) m = multiply(hardEdge(horizontal ? e.kx : e.ky, e.length), m);
    return m;
}

double bareTune(const Matrix2& m) {
    return cells * std::acos((m[0]+m[3])/2) / (2*pi);
}

Envelope bareEnvelope(const Matrix2& mx, const Matrix2& my) {
    Envelope u{};
    for (int plane = 0; plane < 2; ++plane) {
        const auto& m = plane == 0 ? mx : my;
        const double epsilon = plane == 0 ? rmsEmittanceX : rmsEmittanceY;
        const double sine = std::sqrt(1-std::pow((m[0]+m[3])/2, 2));
        const double beta = m[1]/sine, alpha = (m[0]-m[3])/(2*sine);
        u[2*plane] = std::sqrt(epsilon*beta)/radiusScale;
        u[2*plane+1] = -alpha/beta*u[2*plane];
    }
    return u;
}

State initialState(const Envelope& u) {
    State state{};
    std::copy(u.begin(), u.end(), state.begin());
    for (int i=0; i<4; ++i) state[4+4*i+i] = 1;
    state[20] = state[23] = state[24] = state[27] = 1;
    return state;
}

State derivative(const State& u, double kx, double ky, double perveance,
                 double ex, double ey) {
    check(u[0]>0 && u[2]>0, "Nonpositive RMS envelope during integration");
    State d{};
    const double g = perveance/(radiusScale*radiusScale);
    const double sum = u[0]+u[2], force = g/(2*sum), cross = g/(2*sum*sum);
    d[0] = u[1];
    d[1] = -kx*u[0]+ex*ex/std::pow(u[0],3)+force;
    d[2] = u[3];
    d[3] = -ky*u[2]+ey*ey/std::pow(u[2],3)+force;
    // Direct differentiation of the RMS equations, including cross-plane terms.
    const double ax = -kx-3*ex*ex/std::pow(u[0],4)-cross;
    const double ay = -ky-3*ey*ey/std::pow(u[2],4)-cross;
    for (int j=0; j<4; ++j) {
        d[4+j] = u[8+j];
        d[8+j] = ax*u[4+j]-cross*u[12+j];
        d[12+j] = u[16+j];
        d[16+j] = -cross*u[4+j]+ay*u[12+j];
    }
    const double effectiveX = kx-g/(2*u[0]*sum), effectiveY = ky-g/(2*u[2]*sum);
    for (int j=0; j<2; ++j) {
        d[20+j] = u[22+j]; d[22+j] = -effectiveX*u[20+j];
        d[24+j] = u[26+j]; d[26+j] = -effectiveY*u[24+j];
    }
    d[28] = ex/(u[0]*u[0]); d[29] = ey/(u[2]*u[2]);
    return d;
}

State rk4(const State& u, double h, double kx, double ky, double perveance,
          double epsilonX=rmsEmittanceX, double epsilonY=rmsEmittanceY) {
    const double ex = epsilonX/(radiusScale*radiusScale), ey = epsilonY/(radiusScale*radiusScale);
    const auto a = derivative(u,kx,ky,perveance,ex,ey);
    State v{};
    for (int i=0; i<30; ++i) v[i] = u[i]+h/2*a[i];
    const auto b = derivative(v,kx,ky,perveance,ex,ey);
    for (int i=0; i<30; ++i) v[i] = u[i]+h/2*b[i];
    const auto cc = derivative(v,kx,ky,perveance,ex,ey);
    for (int i=0; i<30; ++i) v[i] = u[i]+h*cc[i];
    const auto d = derivative(v,kx,ky,perveance,ex,ey);
    for (int i=0; i<30; ++i) v[i] = u[i]+h/6*(a[i]+2*b[i]+2*cc[i]+d[i]);
    for (double value : v) check(std::isfinite(value), "Nonfinite integration result");
    return v;
}

State integrate(const Envelope& u, double current, double maximumStep,
                std::ostream* profile=nullptr) {
    State state = initialState(u);
    double s = 0;
    if (profile) *profile << s << ',' << state[0]*radiusScale << ',' << state[2]*radiusScale << '\n';
    for (const auto& e : lattice) {
        const int n = static_cast<int>(std::ceil(e.length/maximumStep));
        const double h = e.length/n;
        for (int j=0; j<n; ++j) {
            state = rk4(state,h,e.kx,e.ky,current*perveancePerAmp);
            s += h;
            if (profile) *profile << s << ',' << state[0]*radiusScale << ',' << state[2]*radiusScale << '\n';
        }
    }
    return state;
}

double residual(const State& end, const Envelope& start) {
    double result = 0;
    for (int i=0; i<4; ++i) result = std::max(result, std::abs(end[i]-start[i]));
    return result;
}

Envelope solveLinear(Matrix4 a, Envelope b) {
    for (int k=0; k<4; ++k) {
        int pivot = k;
        for (int i=k+1; i<4; ++i) if (std::abs(a[4*i+k])>std::abs(a[4*pivot+k])) pivot=i;
        check(std::abs(a[4*pivot+k])>1e-13, "Singular envelope Newton system");
        for (int j=k; j<4; ++j) std::swap(a[4*k+j],a[4*pivot+j]);
        std::swap(b[k],b[pivot]);
        for (int i=k+1; i<4; ++i) {
            const double f=a[4*i+k]/a[4*k+k];
            for (int j=k; j<4; ++j) a[4*i+j]-=f*a[4*k+j];
            b[i]-=f*b[k];
        }
    }
    Envelope x{};
    for (int i=3; i>=0; --i) {
        double r=b[i];
        for (int j=i+1; j<4; ++j) r-=a[4*i+j]*x[j];
        x[i]=r/a[4*i+i];
    }
    return x;
}

Envelope matchedEnvelope(Envelope u, double current, double step) {
    for (int iteration=0; iteration<20; ++iteration) {
        const auto end = integrate(u,current,step);
        const double norm = residual(end,u);
        if (norm<2e-12) return u;
        Matrix4 jac{};
        Envelope rhs{};
        for (int i=0; i<4; ++i) {
            rhs[i] = -(end[i]-u[i]);
            for (int j=0; j<4; ++j) jac[4*i+j] = end[4+4*i+j]-(i==j ? 1 : 0);
        }
        const auto delta = solveLinear(jac,rhs);
        bool accepted = false;
        for (double damping=1; damping>=1./1024; damping/=2) {
            Envelope trial{};
            for (int i=0; i<4; ++i) trial[i]=u[i]+damping*delta[i];
            if (trial[0]<=0 || trial[2]<=0) continue;
            try {
                if (residual(integrate(trial,current,step),trial)<norm) {
                    u=trial; accepted=true; break;
                }
            } catch (const std::runtime_error&) { /* Backtrack invalid trial. */ }
        }
        check(accepted,"Envelope Newton line search failed at I="+std::to_string(current));
    }
    throw std::runtime_error("Envelope Newton iteration limit");
}

Matrix4 envelopeMatrix(const State& u) {
    Matrix4 m{};
    std::copy_n(u.begin()+4,16,m.begin());
    return m;
}

double symplecticError(const Matrix4& m) {
    double error=0;
    for (int i=0; i<4; ++i) for (int j=0; j<4; ++j) {
        double value=0;
        for (int p=0; p<4; p+=2) value+=m[4*p+i]*m[4*(p+1)+j]-m[4*(p+1)+i]*m[4*p+j];
        const double expected = i%2==0 && j==i+1 ? 1 : (j%2==0 && i==j+1 ? -1 : 0);
        error=std::max(error,std::abs(value-expected));
    }
    return error;
}

double envelopeSpectralRadius(const Matrix4& m) {
    // A real symplectic 4x4 characteristic polynomial is palindromic:
    // lambda^4 - t*lambda^3 + b*lambda^2 - t*lambda + 1.
    // Solve the quadratic in z=lambda+1/lambda, then recover lambda.
    using Complex = std::complex<double>;
    double trace=0, traceSquare=0;
    for (int i=0; i<4; ++i) {
        trace+=m[4*i+i];
        for (int j=0; j<4; ++j) traceSquare+=m[4*i+j]*m[4*j+i];
    }
    const double b=(trace*trace-traceSquare)/2;
    const auto disc=std::sqrt(Complex(trace*trace-4*(b-2),0));
    double radius=1;
    for (const auto z : {(trace+disc)/2.,(trace-disc)/2.}) {
        const auto root=std::sqrt(z*z-4.);
        radius=std::max({radius,std::abs((z+root)/2.),std::abs((z-root)/2.)});
    }
    return radius;
}

std::array<double,2> tunes(const State& state) {
    // This integral retains the full phase and avoids one-turn eigenphase aliases.
    return {cells*state[28]/(2*pi),cells*state[29]/(2*pi)};
}

void checkParticleMap(const State& u, const Envelope& start) {
    for (int plane=0; plane<2; ++plane) {
        const int j=2*plane, offset=20+4*plane;
        const double ex=(plane==0 ? rmsEmittanceX : rmsEmittanceY)/(radiusScale*radiusScale);
        const double a=start[j]*start[j], b=start[j]*start[j+1];
        const double d=start[j+1]*start[j+1]+ex*ex/a;
        const double m00=u[offset], m01=u[offset+1], m10=u[offset+2], m11=u[offset+3];
        check(std::abs(m00*m11-m01*m10-1)<2e-8,"Particle map determinant");
        const std::array<double,3> propagated{
            m00*m00*a+2*m00*m01*b+m01*m01*d,
            m00*m10*a+(m00*m11+m01*m10)*b+m01*m11*d,
            m10*m10*a+2*m10*m11*b+m11*m11*d};
        const double scale=std::max({a,std::abs(b),d});
        check(std::max({std::abs(propagated[0]-a),std::abs(propagated[1]-b),
                        std::abs(propagated[2]-d)})/scale<2e-8,"Particle covariance periodicity");
        const double phase=u[28+plane];
        check(std::abs((m00+m11)/2-std::cos(phase))<2e-8,"Phase integral versus particle map");
    }
}

std::array<double,2> weakCurrentSlopes(const Envelope& start, double step) {
    // First-order tune perturbation about zero-current matched envelopes:
    // dQx/dI = -1/(4*pi) integral beta_x * dSx/dI ds.
    State state=initialState(start);
    std::array<double,2> integral{};
    const auto integrand=[](const State& u, int plane) {
        const double x=u[0]*radiusScale,y=u[2]*radiusScale;
        const double sigma=plane==0 ? x : y;
        const double epsilon=plane==0 ? rmsEmittanceX : rmsEmittanceY;
        return sigma*sigma/epsilon * perveancePerAmp/(2*sigma*(x+y));
    };
    for (const auto& e : lattice) {
        const int n=static_cast<int>(std::ceil(e.length/step));
        const double h=e.length/n;
        for (int i=0; i<n; ++i) {
            const auto mid=rk4(state,h/2,e.kx,e.ky,0);
            const auto end=rk4(state,h,e.kx,e.ky,0);
            for (int plane=0; plane<2; ++plane)
                integral[plane]+=h/6*(integrand(state,plane)+4*integrand(mid,plane)+integrand(end,plane));
            state=end;
        }
    }
    for (auto& value : integral) value*=-cells/(4*pi);
    return integral;
}

void smoothRoundCheck() {
    // An independent closed-form regression for normalization and factors of 2/4.
    constexpr double k0=.2, epsilon=1e-8;
    for (double chi : {0.,.01,.1,1.,10.}) {
        const double perveance=8*k0*epsilon*chi;
        const double eta=1/(std::sqrt(1+chi*chi)+chi);
        const double sigma=std::sqrt(epsilon/(k0*eta));
        const Envelope start{sigma/radiusScale,0,sigma/radiusScale,0};
        auto state=initialState(start);
        constexpr int n=2000;
        const double length=2*pi/k0;
        for (int j=0; j<n; ++j) state=rk4(state,length/n,k0*k0,k0*k0,perveance,epsilon,epsilon);
        check(residual(state,start)<1e-10,"Smooth round matched-envelope equilibrium");
        check(std::abs(state[28]/length/k0-eta)<2e-12,"Smooth round analytic tune depression");
    }
}

void variationalCheck(const Envelope& start) {
    // Check the complete one-cell Jacobian against finite differences of the
    // nonlinear envelope flow; this independently checks cross-plane factors.
    const double current=1000, step=.005;
    const auto center=integrate(start,current,step);
    double error=0;
    for (int j=0; j<4; ++j) {
        constexpr double h=1e-5;
        auto plus=start,minus=start;
        plus[j]+=h; minus[j]-=h;
        const auto a=integrate(plus,current,step),b=integrate(minus,current,step);
        for (int i=0; i<4; ++i) {
            const double value=(a[i]-b[i])/(2*h),exact=center[4+4*i+j];
            error=std::max(error,std::abs(value-exact)/std::max(1.,std::abs(exact)));
        }
    }
    check(error<1e-8,"Variational matrix versus finite-difference envelope flow");
    std::cout << "variational_finite_difference_scaled_max_error=" << error << '\n';
}
} // namespace

int main(int argc, char** argv) try {
    const double step=argc>1 ? std::stod(argv[1]) : .005;
    const std::string prefix=argc>2 ? argv[2] : "reference";
    check(step>0 && step<=.05,"Maximum step must be in (0,0.05] m");
    std::cout << std::setprecision(17);
    smoothRoundCheck();
    const auto mx=bareCell(true),my=bareCell(false);
    const auto bare=bareEnvelope(mx,my);
    variationalCheck(bare);
    const std::array<double,2> q0{bareTune(mx),bareTune(my)};
    const auto weak=weakCurrentSlopes(bare,step);
    const double weightedSlope=rmsEmittanceX*weak[0]+rmsEmittanceY*weak[1];
    check(std::abs(weightedSlope/(-cells*period*perveancePerAmp/(8*pi))-1)<1e-9,
          "Emittance-weighted weak-current tune-shift sum rule");
    std::cout << "I_A_A=" << alfvenCurrent << " beta_gamma=" << bg << " beta=" << beta0
              << " K_per_amp=" << perveancePerAmp << '\n';
    std::cout << "circumference_m=" << cells*period << " Q0x=" << q0[0] << " Q0y=" << q0[1]
              << " dQx_dI=" << weak[0] << " dQy_dI=" << weak[1] << '\n';
    const auto zero=matchedEnvelope(bare,0,step);
    const auto zeroEnd=integrate(zero,0,step);
    const auto zeroTunes=tunes(zeroEnd);
    for (int i=0; i<2; ++i) check(std::abs(zeroTunes[i]-q0[i])<2e-8,"Zero-current analytic lattice tune");
    // Compare at the actual COF section: after B1 and half of D1.
    auto section=initialState(zero);
    for (const auto e : std::array<Element,2>{{lattice[0],{"half D1",.5,0,0}}}) {
        const int n=static_cast<int>(std::ceil(e.length/step));
        for (int j=0; j<n; ++j) section=rk4(section,e.length/n,e.kx,e.ky,0);
    }
    // Previously recorded native MATCH covariance at e7d1fe5d4 (see report).
    const std::array<double,6> nativeCov{1.8417803817454239e-8,-2.5463302822088885e-6,
        .00056922084793620644,4.4548823792469259e-8,6.1567206471003962e-6,.0019507857161679583};
    double sectionCovError=0;
    for (int plane=0; plane<2; ++plane) {
        const double sigma=section[2*plane]*radiusScale,prime=section[2*plane+1]*radiusScale;
        const double epsilon=plane==0 ? rmsEmittanceX : rmsEmittanceY;
        const std::array<double,3> covariance{sigma*sigma,bg*sigma*prime,
            bg*bg*(prime*prime+epsilon*epsilon/(sigma*sigma))};
        for (int j=0; j<3; ++j) sectionCovError=std::max(sectionCovError,
            std::abs(covariance[j]/nativeCov[3*plane+j]-1));
    }
    check(sectionCovError<3e-8,"Analytic covariance at native MATCH section");
    std::cout << "native_section_covariance_max_relative_error=" << sectionCovError << '\n';
    const auto weakState=integrate(matchedEnvelope(zero,.01,step),.01,step);
    const auto weakTunes=tunes(weakState);
    double weakError=0;
    for (int i=0; i<2; ++i) {
        weakError=std::max(weakError,std::abs((weakTunes[i]-zeroTunes[i])/.01/weak[i]-1));
        check(weakError<2e-5,"Weak-current perturbative tune slope");
    }
    std::cout << "weak_current_slope_max_relative_error=" << weakError << '\n';
    std::ofstream output(prefix+".csv");
    output << std::setprecision(17)
           << "current_A,K,Qx,Qy,eta_x,eta_y,envelope_radius_cell,periodic_residual_scaled,"
              "envelope_symplectic_error,sigma_x_start_m,sigma_y_start_m\n";
    std::ofstream matrices(prefix+"-envelope-matrices.csv");
    matrices << std::setprecision(17) << "current_A";
    for (int i=0; i<16; ++i) matrices << ",m" << i/4 << i%4;
    matrices << '\n';
    Envelope matched=zero;
    for (int index=0; index<=100; ++index) {
        const double current=index*100.;
        matched=matchedEnvelope(matched,current,step);
        const auto end=integrate(matched,current,step);
        const auto q=tunes(end);
        const auto m=envelopeMatrix(end);
        checkParticleMap(end,matched);
        const double symplectic=symplecticError(m);
        check(symplectic<3e-7,"Envelope variational map symplecticity");
        const double radius=envelopeSpectralRadius(m);
        matrices << current;
        for (double value : m) matrices << ',' << value;
        matrices << '\n';
        output << current << ',' << current*perveancePerAmp << ',' << q[0] << ',' << q[1] << ','
               << q[0]/q0[0] << ',' << q[1]/q0[1] << ',' << radius << ',' << residual(end,matched)
               << ',' << symplectic << ',' << matched[0]*radiusScale << ',' << matched[2]*radiusScale << '\n';
        if (index==0 || index==1 || index==10 || index==50 || index==100)
            std::cout << "I_A=" << current << " Qx=" << q[0] << " Qy=" << q[1]
                      << " eta_x=" << q[0]/q0[0] << " eta_y=" << q[1]/q0[1]
                      << " envelope_radius_cell=" << radius << '\n';
        if (index==0 || index==10 || index==50 || index==100) {
            std::ofstream profile(prefix+"-profile-"+std::to_string(index*100)+"A.csv");
            profile << std::setprecision(17) << "s_m,sigma_x_m,sigma_y_m\n";
            integrate(matched,current,step,&profile);
        }
    }
    std::cout << "PASS: smooth-round formula; variational finite differences; zero-current optics and section covariance; weak-current slope and sum rule; "
                 "101 periodic envelopes, particle maps, phases and symplecticity checks.\n";
    return 0;
} catch (const std::exception& error) {
    std::cerr << "FAIL: " << error.what() << '\n';
    return 1;
}
