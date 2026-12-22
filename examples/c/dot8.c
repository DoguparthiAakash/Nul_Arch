int x[8] = {0x01020304, 0x05060708, 0x090A0B0C, 0x0D0E0F10, -1, 2, -3, 4};
int w[8] = {0x01010101, 0x02020202, 0x03030303, 0x04040404, 5, 6, 7, 8};

int dot_c(int a, int b) {
    int s = 0;
    for (int i = 0; i < 4; i++) {
        char p = (a >> (8 * i)) & 255;
        char q = (b >> (8 * i)) & 255;
        s += p * q;
    }
    return s;
}

int main() {
    int acc = 0, check = 0;
    for (int i = 0; i < 8; i++) {
        acc = __sdot4(x[i], w[i], acc);
        check += dot_c(x[i], w[i]);
    }
    print(acc);
    print(check);
    return acc;
}
