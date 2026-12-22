; NUL-OS kernel 0.2.0 - runs on the NUL JS core (NUL-ISA v0.1 + NUL-Q)
;
; Memory map (fixed convention between kernel and host shell):
;   0x80010000  command buffer, zero-terminated (written by host before boot)
;   0x80010100  calc arg 1 (word), 0x80010104 calc arg 2 (word)
;   0x80010200  help text           0x80010500  version text
;   0x80010600  unknown-cmd text    0x80010700  "sum = "
;   0x80010740  "prod = "           0x80010780  "P(q0=1) = "
;   0x800107C0  "/65536\n"          0x80010800  "quantum roll: "
;   0x80010840  "\n"
;   0x80010900  "help"  0x80010910 "ver"  0x80010920 "qbell"
;   0x80010930  "qroll" 0x80010940 "calc" 0x80010950 "echo "
;   0x8003FF00  MMIO console (byte stores are echoed by the core)
;   0x8003FC00  kernel stack (grows down)
;
; r0 = zero, r30 = lr, r31 = sp, r20 = console port (reserved)

boot:
  li r20, 0x8003FF00
  li r21, 0x80010000        ; command buffer
  li r1, 0x80010900
  mov r2, r21
  bl streq
  cbnz r4, do_help
  li r1, 0x80010910
  mov r2, r21
  bl streq
  cbnz r4, do_ver
  li r1, 0x80010920
  mov r2, r21
  bl streq
  cbnz r4, do_qbell
  li r1, 0x80010930
  mov r2, r21
  bl streq
  cbnz r4, do_qroll
  li r1, 0x80010940
  mov r2, r21
  bl streq
  cbnz r4, do_calc
  li r1, 0x80010950
  mov r2, r21
  bl streqp                 ; prefix match: "echo ..."
  cbnz r4, do_echo
  li r1, 0x80010600
  bl print_str
  b done

do_help:
  li r1, 0x80010200
  bl print_str
  b done

do_ver:
  li r1, 0x80010500
  bl print_str
  b done

; Bell pair on NUL-Q: |00> -> H(q0) -> CNOT(q0,q1) -> P(q0=1) ~= 1/2
do_qbell:
  qinit 2
  qh 0
  qcx 0, 1
  qprob r22, 0
  li r1, 0x80010780
  bl print_str
  mov r1, r22
  bl print_dec
  li r1, 0x800107C0
  bl print_str
  b done

; Quantum RNG: 8 qubits, H on all, measure all, print the byte
; (result built into r22: print_str/print_dec clobber r5-r7,r10,r31)
do_qroll:
  qinit 8
  qh 0
  qh 1
  qh 2
  qh 3
  qh 4
  qh 5
  qh 6
  qh 7
  qmeas r10, 0
  qmeas r11, 1
  qmeas r12, 2
  qmeas r13, 3
  qmeas r14, 4
  qmeas r15, 5
  qmeas r16, 6
  qmeas r17, 7
  li r18, 1
  li r19, 2
  li r9, 3
  lslv r5, r11, r18
  or r5, r5, r10
  lslv r6, r12, r19
  or r5, r5, r6
  lslv r6, r13, r9
  or r5, r5, r6
  li r9, 4
  lslv r6, r14, r9
  or r5, r5, r6
  li r9, 5
  lslv r6, r15, r9
  or r5, r5, r6
  li r9, 6
  lslv r6, r16, r9
  or r5, r5, r6
  li r9, 7
  lslv r6, r17, r9
  or r5, r5, r6
  mov r22, r5
  li r1, 0x80010800
  bl print_str
  mov r1, r22
  bl print_dec
  li r1, 0x80010840
  bl print_str
  b done

; (print first, then compute into r1: print_str/print_dec clobber r5-r7,r10,r31)
do_calc:
  li r1, 0x80010700
  bl print_str
  li r5, 0x80010100
  lw r1, [r5]
  addi r5, r5, 4
  lw r2, [r5]
  add r1, r1, r2
  bl print_dec
  li r1, 0x80010840
  bl print_str
  li r1, 0x80010740
  bl print_str
  li r5, 0x80010100
  lw r1, [r5]
  addi r5, r5, 4
  lw r2, [r5]
  mul r1, r1, r2
  bl print_dec
  li r1, 0x80010840
  bl print_str
  b done

; echo <text>: print everything after "echo "
do_echo:
  addi r1, r21, 5
  bl print_str
  li r1, 0x80010840
  bl print_str
  b done

done:
  hlt

; ---- streqp(r1 = prefix, r2 = buffer) -> r4 = 1 if buffer starts with prefix ----
streqp:
  mov r5, r1
  mov r6, r2
sp_loop:
  lbu r7, [r5]
  cbz r7, sp_yes
  lbu r8, [r6]
  bne r7, r8, sp_no
  addi r5, r5, 1
  addi r6, r6, 1
  b sp_loop
sp_yes:
  li r4, 1
  ret
sp_no:
  li r4, 0
  ret

; ---- streq(r1 = expected, r2 = actual) -> r4 = 1/0 ----
streq:
  mov r5, r1
  mov r6, r2
sq_loop:
  lbu r7, [r5]
  lbu r8, [r6]
  bne r7, r8, sq_no
  cbz r7, sq_yes
  addi r5, r5, 1
  addi r6, r6, 1
  b sq_loop
sq_yes:
  li r4, 1
  ret
sq_no:
  li r4, 0
  ret

; ---- print_str(r1 = ptr, NUL-terminated) ----
print_str:
  mov r5, r1
ps_loop:
  lbu r6, [r5]
  cbz r6, ps_done
  sb r6, [r20]
  addi r5, r5, 1
  b ps_loop
ps_done:
  ret

; ---- print_dec(r1 = signed value) ----
print_dec:
  li r31, 0x8003FC00
  swp r0, [r31], #-4        ; bottom sentinel: stops the pop loop
  mov r5, r1
  cbz r5, pd_zero
  blt r5, r0, pd_neg
  b pd_conv
pd_neg:
  li r7, 45                 ; '-'
  sb r7, [r20]
  sub r5, r0, r5
pd_conv:
  li r10, 10
pd_loop:
  udiv r6, r5, r10
  urem r7, r5, r10
  addi r7, r7, 48
  swp r7, [r31], #-4        ; push digit
  mov r5, r6
  cbnz r5, pd_loop
pd_print:
  addi r31, r31, 4          ; pop upward: last pushed = most significant
  lw r7, [r31]
  cbz r7, pd_done
  sb r7, [r20]
  b pd_print
pd_done:
  ret
pd_zero:
  li r7, 48                 ; '0'
  sb r7, [r20]
  ret
