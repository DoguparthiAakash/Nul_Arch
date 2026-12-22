int length(char *s) {
    int n = 0;
    while (*s++) n++;
    return n;
}

void reverse(char *s, int n) {
    for (int i = 0, j = n - 1; i < j; i++, j--) {
        char t = s[i];
        s[i] = s[j];
        s[j] = t;
    }
}

int main() {
    char word[] = "architecture";
    int n = length(word);
    print(n);                  // 12
    reverse(word, n);
    for (int i = 0; i < 5; i++) print(word[i]);   // e r u t c
    return n;
}
