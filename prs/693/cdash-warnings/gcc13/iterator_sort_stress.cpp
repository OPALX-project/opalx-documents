#include <algorithm>
#include <iostream>
#include <random>
#include <ranges>
#include <vector>
#include <tps/Algebra/SliceIterator.h>

int main() {
    std::mt19937 generator(693);
    int cases = 0;
    for (int count : {0, 1, 2, 3, 4, 7, 15, 16, 17, 31, 32, 33, 63, 64, 65, 127, 257}) {
        for (int stride : {-7, -3, -1, 1, 3, 7}) {
            for (int pattern = 0; pattern < 20; ++pattern) {
                constexpr int sentinel = 1000003;
                std::vector<int> data(2 + std::max(1, count) * std::abs(stride), sentinel);
                int* origin = data.data() + 1;
                if (stride < 0 && count) origin += (count - 1) * -stride;
                std::vector<int> expected(count);
                for (int i = 0; i < count; ++i) {
                    expected[i] = pattern == 0 ? count - i
                                              : pattern == 1 ? i : int(generator() % 21) - 10;
                    origin[i * stride] = expected[i];
                }
                const auto original = data;
                std::sort(expected.begin(), expected.end());
                tps::SliceIterator<int> first(origin, stride), last(origin, stride, count);
                std::ranges::sort(first, last);
                for (int i = 0; i < count; ++i)
                    if (origin[i * stride] != expected[i]) return 1;
                std::vector<bool> touched(data.size(), false);
                for (int i = 0; i < count; ++i)
                    touched[origin + i * stride - data.data()] = true;
                for (std::size_t i = 0; i < data.size(); ++i)
                    if (!touched[i] && data[i] != original[i]) return 2;
                if (last - first != count) return 3;
                if (first == tps::SliceIterator<int>(origin, stride + (stride > 0 ? 1 : -1)))
                    return 4;
                ++cases;
            }
        }
    }
    std::cout << cases << " sorting cases passed (including canaries and iterator identity).\n";
}
