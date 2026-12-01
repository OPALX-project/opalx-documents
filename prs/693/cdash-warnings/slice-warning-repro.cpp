#include <algorithm>
#include <ranges>
#include <tps/Algebra/SliceIterator.h>
int main() {
    int values[12]{};
    for (int i = 0; i < 4; ++i) values[3*i+2] = 4-i;
    tps::SliceIterator<int> begin(values+2, 3, 0), end(values+2, 3, 4);
    std::ranges::sort(begin, end);
    for (int i = 0; i < 4; ++i) if (values[3*i+2] != i+1) return 1;
    return 0;
}
