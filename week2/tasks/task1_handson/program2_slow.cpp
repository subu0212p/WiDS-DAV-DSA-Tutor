// Student's doubt: "Count ways to climb n stairs (1 or 2 steps). Right answer for small n,
// but the judge says Time Limit Exceeded for n = 45. Why?"
#include <iostream>
using namespace std;
long long ways(int n) {
    if (n <= 1) return 1;
    return ways(n - 1) + ways(n - 2);
}
int main() {
    int n;
    cin >> n;
    cout << ways(n) << "\n";
}
