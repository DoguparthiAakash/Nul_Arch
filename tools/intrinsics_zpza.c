int lock;
int counter;
int main(void) {
    int a = 0x01020304, b = 0x7F7F0102, i, old;
    print(__padd8(a, b));
    print(__psub8(a, b));
    print(__paddsat8(0x7F7F7F7F, 0x01010101));
    print(__pmax8(0x01FF0203, 0x02000104));
    print(__phsum8(0x01020304));
    counter = 5;
    old = __amoadd(&counter, 3); print(old); print(counter);
    old = __amoswap(&counter, 100); print(old); print(counter);
    print(__cas(&lock, 0, 1)); print(lock);      /* succeeds: old 0, lock 1 */
    print(__cas(&lock, 0, 2)); print(lock);      /* fails: old 1, lock stays 1 */
    return 0;
}
