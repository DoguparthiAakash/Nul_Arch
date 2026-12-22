int data[12] = {42, 7, 19, 3, 88, 21, 5, 64, 1, 30, 12, 56};

void sort(int *a, int n) {
    for (int i = 0; i < n - 1; i++) {
        for (int j = 0; j < n - 1 - i; j++) {
            if (a[j] > a[j + 1]) {
                int t = a[j];
                a[j] = a[j + 1];
                a[j + 1] = t;
            }
        }
    }
}

int main() {
    sort(data, 12);
    for (int i = 0; i < 12; i++) print(data[i]);
    return data[0];
}
