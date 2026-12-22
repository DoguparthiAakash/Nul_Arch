#define N 200
char composite[N];

int main() {
    int count = 0;
    for (int i = 2; i < N; i++) {
        if (!composite[i]) {
            count++;
            for (int j = i * i; j < N; j += i) composite[j] = 1;
        }
    }
    print(count);          // 46
    return count;
}
