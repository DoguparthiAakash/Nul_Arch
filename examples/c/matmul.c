int A[4][4], B[4][4], C[4][4];

int main() {
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++) {
            A[i][j] = i + j;
            B[i][j] = i == j ? 2 : 1;
        }
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++) {
            int acc = 0;
            for (int k = 0; k < 4; k++) acc += A[i][k] * B[k][j];
            C[i][j] = acc;
        }
    int trace = 0;
    for (int i = 0; i < 4; i++) trace += C[i][i];
    print(C[1][2]);
    print(trace);
    return trace;
}
