#include <array>
#include <cstddef>
#include <optional>
#include <type_traits>
#include <cstdio>
class Match {
public:
  struct Diagnostics {
#ifdef EXPLICIT_CTOR
    Diagnostics() {}
#endif
    double current=0, updateResidual=0;
    std::size_t ns=1, iterations=0, evaluations=0;
    std::array<std::array<double,4>,4> matrix{};
  };
  struct Result { std::optional<Diagnostics> kv; };
private:
  std::optional<Result> result;
};
int main() {
  Match::Result r;
#ifdef VALUE_EMPLACE
  r.kv.emplace(Match::Diagnostics{});
#else
  r.kv.emplace();
#endif
  std::printf("default_constructible=%d ns=%zu current=%g m00=%g\n",
      int(std::is_default_constructible_v<Match::Diagnostics>),
      r.kv->ns, r.kv->current, r.kv->matrix[0][0]);
  return r.kv->ns!=1 || r.kv->current!=0 || r.kv->matrix[0][0]!=0;
}
