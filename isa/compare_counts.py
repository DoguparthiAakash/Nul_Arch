"""Dynamic instruction counts: hand-written NUL-ISA vs clang -O2 (no loop unrolling) RV32IM+Zbb for the same algorithms.
INDICATIVE ONLY: assembly vs compiler output, instruction count is not performance (no CPI/frequency),
and sdot4/csel/madd/indexed addressing are the ISA features being exercised."""
import os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nulisa as N, cosim
C = {
"fib": "void kern(void){unsigned*p=(unsigned*)0x80010000u;unsigned a=0,b=1;for(int i=0;i<20;i++){p[i]=a;unsigned t=a+b;a=b;b=t;}}",
"bsort": "void kern(void){unsigned*p=(unsigned*)0x80010000u;unsigned x=1;for(int i=0;i<16;i++){x=((x+37)^0x55)&0xFF;p[i]=x;}"
         "for(int k=0;k<15;k++)for(int j=0;j<15;j++){unsigned a=p[j],b=p[j+1];if(b<a){p[j]=b;p[j+1]=a;}}}",
"dot": "void kern(void){unsigned*p=(unsigned*)0x80010000u;unsigned x=0x80FF7F01u;for(int i=0;i<16;i++){p[i]=x;p[16+i]=(x>>8)|(x<<24);x+=0x0F1E2D3Cu;}"
       "int s=0;for(int i=0;i<16;i++){unsigned a=p[i],b=p[16+i];for(int k=0;k<4;k++)s+=(signed char)(a>>8*k)*(signed char)(b>>8*k);}p[32]=s;}",
"matmul": "void kern(void){unsigned*p=(unsigned*)0x80010000u;for(int k=0;k<16;k++){p[k]=3*k-7;p[16+k]=(5*k)^9;}"
          "for(int i=0;i<4;i++)for(int j=0;j<4;j++){unsigned s=0;for(int k=0;k<4;k++)s+=p[4*i+k]*p[16+4*k+j];p[32+4*i+j]=s;}}",
}
START = ".text\n.globl _start\n_start:\n li sp, 0x80030000\n call kern\n j nul_dump\n"


def main():
    tmp = tempfile.mkdtemp(prefix="nulcnt_"); fl = ["clang", "--target=riscv32", "-march=rv32im_zbb", "-mabi=ilp32", "-mno-relax", "-nostdlib", "-ffreestanding"]
    print(f"{'kernel':7s} {'NUL':>6s} {'RV32IM+Zbb -O2':>15s} {'ratio':>6s}   correct")
    for nm, src in C.items():
        open(f"{tmp}/{nm}.c", "w").write(src); open(f"{tmp}/{nm}_s.S", "w").write(START)
        subprocess.run(fl + ["-O2", "-fno-unroll-loops", "-mllvm", "-unroll-threshold=0", "-c", f"{tmp}/{nm}.c", "-o", f"{tmp}/{nm}.o"], check=True)
        subprocess.run(fl + ["-c", f"{tmp}/{nm}_s.S", "-o", f"{tmp}/{nm}_s.o"], check=True)
        subprocess.run(fl + ["-c", f"{HERE}/dump_wrap.S", "-o", f"{tmp}/dw.o"], check=True)
        open(f"{tmp}/q.ld", "w").write("ENTRY(_start) SECTIONS { . = 0x80000000; .text : { *(.text*) } }\n")
        subprocess.run(["ld.lld", "-T", f"{tmp}/q.ld", f"{tmp}/{nm}_s.o", f"{tmp}/{nm}.o", f"{tmp}/dw.o", "-o", f"{tmp}/{nm}.elf"], check=True)
        nmout = subprocess.run(["llvm-nm", "-S", f"{tmp}/{nm}.elf"], capture_output=True, text=True).stdout
        m = re.search(r"([0-9a-f]+) ([0-9a-f]+) T kern", nmout); lo = int(m[1], 16); hi = lo + int(m[2], 16)
        r = subprocess.run(["qemu-system-riscv32", "-M", "virt", "-cpu", "rv32,zbb=true", "-bios", "none", "-kernel", f"{tmp}/{nm}.elf", "-nographic",
                            "-monitor", "none", "-serial", "stdio", "-singlestep", "-d", "exec,nochain", "-D", f"{tmp}/{nm}.log"],
                           capture_output=True, text=True, timeout=300)
        w = [int(x, 16) for x in r.stdout.split()]
        n = sum(1 for l in open(f"{tmp}/{nm}.log") if (mm := re.search(r"\[[0-9a-f]+/([0-9a-f]+)/", l)) and lo <= int(mm[1], 16) < hi)
        want = cosim.oracle(nm); ok = all(w[i] == v for i, v in want.items())
        core = N.Core(N.assemble(open(f"{HERE}/programs/{nm}.nul").read())[0]); nn = core.run()
        print(f"{nm:7s} {nn:6d} {n:15d} {nn / n:6.2f}   {'C result matches oracle' if ok else 'C RESULT WRONG'}")


if __name__ == "__main__":
    main()
