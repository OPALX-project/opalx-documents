#include <Kokkos_Core.hpp>
#include <iomanip>
#include <iostream>
#include <sstream>
#include "tps/Algebra/Tps.hpp"

int main() {
    Kokkos::ScopeGuard runtime;
    using S = tps::Tps<double>;
    S::setGlobalTruncOrder(S::EXACT);
    S source(2, 1);
    source[0] = 2;
    source[2] = 1;
    S::setGlobalTruncOrder(1);
    auto filtered = source.filter(0, 2);
    S::setGlobalTruncOrder(S::EXACT);
    auto x = S::makeVariable(1, 0);
    auto sum = filtered + x;
    std::cout << std::setprecision(17)
              << "FILTER stored_x2=" << filtered[2]
              << " precision_after_restore=" << filtered.getTruncOrder()
              << " sum_stored_order=" << sum.getMaxOrder()
              << " sum_x2=" << (sum.getSize() > 2 ? sum.getCoefficient(2) : 0) << '\n';
    S p(1, 1);
    p[0] = 2;
    p[1] = 3;
    p *= p[0];
    std::cout << "ALIAS constant=" << p[0] << " x=" << p[1]
              << " expected_constant=4 expected_x=6\n";
    S high(100, 1);
    high[100] = 1;
    std::stringstream stream;
    stream << high;
    std::cout << "SERIALIZED\n" << stream.str();
    S restored;
    stream >> restored;
    std::cout << "ROUNDTRIP fail=" << stream.fail()
              << " constant=" << restored[0] << " x100=" << restored[100] << '\n';
}
