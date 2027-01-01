# Matching notes

The project's record of how Watcom turns C into the bytes in UFO2P.EXE and TACP.EXE: flags, idioms and traps that we have **verified on our own binaries**. Each entry says where it was seen (function address, EXE) and when.

Phase 4 recorded the compiler and the default flags per EXE (whole-binary scans, below) and the idioms calibrated on our own probe; Phase 5 and later add per-function entries. Raw observations go to [learnings.md](learnings.md) first and move here once confirmed. The evidence behind each compiler and flag claim lives in [toolchain.md](toolchain.md#compiler).

## Compiler and flags per module

| Module / file glob | EXE | Compiler@version | Flags | Evidence | Date |
|---|---|---|---|---|---|
| * | UFO2P.EXE | wcc386@10.6 | -4r -s -fpi | runtime.csv + probe scan + cppscan (toolchain.md "Result") | 2026-10-21 |
| * | TACP.EXE | wcc386@10.6 | -4r -s -fpi | runtime.csv + probe scan + cppscan (toolchain.md "Result") | 2026-10-21 |
| src/tacp/u_0006fbd0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0001 approved by ayrtondenner (re-gate log under build/flags/) | 2026-10-30 |
| src/ufo2p/u_00026dd0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0003 approved by ayrtondenner (re-gate log under build/flags/) | 2026-10-30 |
| src/tacp/u_00021a90.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0008 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-01 |
| src/tacp/u_000443f0.c | TACP.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0009 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-01 |
| src/tacp/u_00074420.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0012 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-01 |
| src/tacp/u_0008e720.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0015 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-01 |
| src/ufo2p/u_0002e710.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0024 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-01 |
| src/ufo2p/u_00060140.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0031 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-01 |
| src/ufo2p/u_0006ee50.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0032 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-01 |
| src/ufo2p/u_00071740.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0033 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-01 |
| src/ufo2p/u_00089240.c | UFO2P.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0036 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-01 |
| src/ufo2p/u_000ab080.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0041 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-01 |
| src/ufo2p/u_000b4470.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0043 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-01 |
| src/ufo2p/u_000b76d0.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0044 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-01 |
| src/tacp/u_00015f80.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0045 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-03 |
| src/tacp/u_000a6100.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0046 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-03 |
| src/tacp/u_000a87c0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0048 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-03 |
| src/ufo2p/u_00041ef0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0049 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-03 |
| src/ufo2p/u_00051810.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0050 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-03 |
| src/ufo2p/u_00092250.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0051 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-03 |
| src/ufo2p/u_000b63c0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0052 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-03 |
| src/tacp/u_0001df90.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0053 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-03 |
| src/tacp/u_00095780.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0054 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-03 |
| src/tacp/u_00098010.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0055 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-03 |
| src/ufo2p/u_000477b0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0056 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-03 |
| src/ufo2p/u_0005f750.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0057 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-03 |
| src/tacp/u_00048350.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0058 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-07 |
| src/tacp/u_0004b8b0.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0059 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-07 |
| src/tacp/u_000a9720.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0060 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-07 |
| src/tacp/u_000b1de0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0061 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-07 |
| src/ufo2p/u_00063480.c | UFO2P.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0064 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-07 |
| src/ufo2p/u_00073000.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0065 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-07 |
| src/ufo2p/u_000989d0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0066 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-07 |
| src/ufo2p/u_000a74d0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0068 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-07 |
| src/ufo2p/u_000130b0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0062 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-07 |
| src/ufo2p/u_00050c60.c | UFO2P.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0063 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-07 |
| src/ufo2p/u_000a59f0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0067 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-07 |
| src/ufo2p/u_000502b0.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0071 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-13 |
| src/tacp/u_00063100.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0069 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-13 |
| src/tacp/u_0009d140.c | TACP.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0070 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-13 |
| src/ufo2p/u_00076240.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0035 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-20 |
| src/tacp/u_000743a0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0077 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-20 |
| src/ufo2p/u_00051be0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0086 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-20 |
| src/ufo2p/u_0005e910.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0087 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-20 |
| src/ufo2p/u_000606e0.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0088 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-20 |
| src/ufo2p/u_000880f0.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0089 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-20 |
| src/ufo2p/u_000a2f60.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0090 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-20 |
| src/ufo2p/u_000b7740.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0091 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-20 |
| src/ufo2p/u_0005db20.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0029 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-24 |
| src/tacp/u_000a5ba0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0018 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-24 |
| src/tacp/u_00032980.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0092 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-28 |
| src/tacp/u_0003a120.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0093 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-28 |
| src/tacp/u_00077d90.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0094 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-28 |
| src/tacp/u_000a5c10.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0096 approved by ayrtondenner (re-gate log under build/flags/) | 2026-11-28 |
| src/tacp/u_000a1340.c | TACP.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0113 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_000b4990.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0115 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_0002f220.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0117 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_0002fa60.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0118 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_00049a80.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0120 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_00051150.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0122 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_00051fd0.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0123 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_0008eab0.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0125 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_00094280.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0126 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_000bff90.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0128 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_00069750.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0076 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_00086330.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0078 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_0008e720.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0111 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_0009f5f0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0080 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_000a3460.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0081 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_0002f750.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0082 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_0002f7a0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0083 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_0004c9f0.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0084 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_0002e540.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0023 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_0004c350.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0074 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_000890e0.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0109 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_0009c1a0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0006 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_00039f50.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0099 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_0003a780.c | TACP.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0100 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_00040e30.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0101 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_00057870.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0103 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_00063100.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0104 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_00065d70.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0106 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_00067930.c | TACP.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0108 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_0008e340.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0110 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_000b6e50.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0132 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_000135a0.c | UFO2P.EXE | wcc386@10.6 | -4r -fpi | F-0133 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_0004f6b0.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0102 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_000642e0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0105 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_00012f00.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0129 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_000613d0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0130 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_0004f060.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0135 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_00077f30.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0137 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_000b5020.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0138 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_000b58d0.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0139 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_0005b360.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0010 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_000aa940.c | TACP.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0020 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_00027a00.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0022 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_00051d00.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0027 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_0009a5d0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0040 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/ufo2p/u_000b3400.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0042 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_00093bb0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0079 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_00067110.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0107 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_000a0c60.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0112 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-04 |
| src/tacp/u_00079e00.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0013 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-08 |
| src/tacp/u_000414d0.c | TACP.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0073 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-08 |
| src/ufo2p/u_00050c60.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0085 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-08 |
| src/tacp/u_000afdd0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0095 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-08 |
| src/tacp/u_00010010.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0097 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-08 |
| src/tacp/u_000b9ba0.c | TACP.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0116 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-08 |
| src/ufo2p/u_0005c940.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0136 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-08 |
| src/ufo2p/u_000383f0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0119 approved by ayrtondenner (re-gate log under build/flags/) | 2026-12-08 |
| src/tacp/u_0001f9e0.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0140 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-11 |
| src/ufo2p/u_0005e910.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0141 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-11 |
| src/ufo2p/u_00081a60.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0142 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-11 |
| src/tacp/u_00010e50.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0143 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_00011af0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0144 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_00019240.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0145 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_0003d8a0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0147 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_00040b40.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0148 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_000437f0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0150 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_0004b8b0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0151 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_00057870.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0152 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_00058be0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0153 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_0007e3c0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0154 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_00087270.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0155 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_0009b0e0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0156 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_000a0c60.c | TACP.EXE | wcc386@10.5 | -4r -oneatx -s -fpi | F-0157 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_000a9720.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0159 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/tacp/u_000ab670.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0160 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_0001dc90.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0161 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_0002da30.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0162 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_00030a10.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0163 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_000381f0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0164 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_0004dfd0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0165 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_0006eb10.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0167 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_000709d0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0168 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_000711a0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0169 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_00072f00.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0170 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_00072f80.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0171 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_00076000.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0172 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_000a58d0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0174 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_000a7520.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0175 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_000ac4a0.c | UFO2P.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0176 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_000b7740.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0177 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-25 |
| src/ufo2p/u_0002e430.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0178 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-27 |
| src/ufo2p/u_00030100.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0134 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-30 |
| src/tacp/u_0004d220.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0075 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_00013ab0.c | TACP.EXE | wcc386@10.6 | -4r -fpi | F-0179 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_00054f20.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0180 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_0005e340.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0181 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_00067930.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0182 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_0006afb0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0183 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_0006bcb0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0184 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_00077df0.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0186 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_0007a6b0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0187 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_000a6ef0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0189 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_000af4d0.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0190 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_000b1860.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0191 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_000b2040.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0192 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_000be480.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0194 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_00033bd0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0195 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_00053770.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0196 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_00063480.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0197 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_00067de0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0198 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_00071310.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0199 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_0007a4f0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0200 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_00080630.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0201 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_00081360.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0202 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_00085350.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0203 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_0009cedc.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0204 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_000a61e0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0205 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_000a83f0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0206 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_000ad4e0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0207 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_000b0150.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0209 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_000b1a00.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0210 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_000b23f0.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0211 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_000bd4a0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0212 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_000ae260.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0213 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/ufo2p/u_000502b0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0214 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_000a1610.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0215 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_0006dfe0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0185 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2026-12-31 |
| src/tacp/u_0001dbe0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0217 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00036de0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0219 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00038cf0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0220 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_0003c180.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0221 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_0003c3c0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0222 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_0003d8a0.c | TACP.EXE | wcc386@10.5 | -4r -oneatx -s -fpi | F-0223 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00041140.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0225 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00044df0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0227 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00045260.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0228 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_0004ae20.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0229 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_0004b6a0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0230 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_0004e690.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0231 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00053bc0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0232 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00054f20.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0233 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_000594d0.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0235 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00059970.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0236 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_0005a7e0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0237 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_0005b0e0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0238 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_0005fea0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0239 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00061520.c | TACP.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0240 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00062740.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0241 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00064b60.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0242 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_0006c750.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0243 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00075ef0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0245 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00079c40.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0246 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_0007afb0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0247 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00093080.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0249 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00095630.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0250 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00098c00.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0251 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00099d40.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0252 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_0009f4f0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0254 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_0009f700.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0255 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_000a3160.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0257 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_000ac450.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0259 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_000af4d0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0261 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_000b15b0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0263 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_000b1b70.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0264 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_000bc770.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0266 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_00010010.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0267 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_00029900.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0268 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_0002b810.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0269 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_00032700.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0271 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000362b0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0273 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_0003c620.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0274 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_00041c00.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0275 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_00048d30.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0276 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_0004ab30.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0278 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_0004d390.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0279 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_00051a90.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0281 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_0005bed0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0282 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000606e0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0285 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000629e0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0286 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_00072e70.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0288 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_00076000.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0290 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_00077f30.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0291 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000784a0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0292 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_0008c860.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0293 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_00092460.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0294 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_0009a420.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0295 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_0009b0b0.c | UFO2P.EXE | wcc386@10.6 | -4r -ox -s -fpi | F-0296 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000a31e0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0297 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000a8e10.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0298 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000a96b0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0299 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000a99d0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0300 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000aa5f0.c | UFO2P.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0301 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000ac510.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0302 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000b8000.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0307 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_00075630.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0289 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000738c0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0034 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000b0f70.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0303 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000b7b00.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0306 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00072ae0.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0244 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_00066460.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0287 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_0002f460.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0270 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000514a0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0280 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_000b58d0.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0304 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00033560.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0218 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_000a1340.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0256 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_00040b40.c | TACP.EXE | wcc386@10.5 | -4r -oneatx -s -fpi | F-0224 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/ufo2p/u_00060c50.c | UFO2P.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0308 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |
| src/tacp/u_000a6d10.c | TACP.EXE | wcc386@10.6 | -4r -oneatx -s -fpi | F-0309 approved by ayrtondenner via Claude Code (re-gate log under build/flags/) | 2027-01-01 |

Both rows are the `*` default of `config/cflags.txt`, a whole-binary result per EXE (D-09). 10.5 gives the same objects as 10.6 on the probe, and 11.0 ties with 10.6 at `-4r` on the decisive idioms (still tied after the two Phase 5 leaf matches, which separate no candidate; Phase 6 records the evidence of each pilot match). The 40 (UFO2P) and 32 (TACP) functions that call `__CHK` were built without `-s`; they get their own rows once a match reaches one (neither Phase 5 match calls `__CHK`). The first two hand matches (UFO2P func_000A3980 in `src/ufo2p/u_000a34f0.c`, TACP func_00055080 in `src/tacp/u_00054f20.c`) both matched under the `*` default, so no per-glob rule exists yet ([toolchain.md "Phase 5 match evidence"](toolchain.md#phase-5-match-evidence)). The flags table with the evidence for each flag is [toolchain.md "Flags"](toolchain.md#flags).

### Sibling C in a flags landing (owner ruling 2026-12-08)

Matched C keeps its shape ([ceremonies.md](ceremonies.md#the-one-rule-matched-c-keeps-its-shape)), with one narrow exception for a per-unit rule change. A flags landing may change the C of an already-matched sibling in the proposal's unit only when all four hold:

1. the sibling's new C is exact under both the unit's old rule and the proposal's new rule;
2. it lands in the same `flags approve` commit as the rule, so the gate proves the whole unit under the new rule;
3. that commit names the sibling whose C changed and why;
4. the change keeps the function's meaning: C89, the project's style, no inline assembly or `#pragma`.

No other matched function changes C this way, and a sibling that no meaning-preserving C makes exact under both rules blocks the proposal. The tooling holds the first three: `flags adopt ID --rewrites NAME ...` records the sibling on the proposal, `flags regate` keeps its new C and re-proves it under the unit's old rule (failing the regate otherwise), and `flags approve` permits exactly the listed names and writes a `rewrites NAME: ...` line with the reason into the match commit ([workflow.md](workflow.md)). The fourth is the owner's review of the C. Found by spike 014 ([README](../.planning/spikes/014-flag-neighbours/README.md), E4 and E5): F-0073 swaps the declarations `int i; int j;` in tacp func_00041720, F-0119 reads `p->f_66` into a local first in ufo2p func_00038510.

## Known idioms

C shapes and the code Watcom emits for them (switches, loops, byte compares, struct copies, division by constants, register allocation order).

Calibrated 2026-10-21 on our clean-room probe `probe/cg_basic.c`, compiled with 10.5, 10.6 and 11.0 over ten flag sets (`uv run reverseapoc probe calibrate`; the table is in [probe/README.md](../probe/README.md)). 10.5 and 10.6 give byte-identical objects in all ten flag sets, so "10.x" below means both. Mnemonics and counts only.

| Construct | 10.x | 11.0 | Reads as |
|---|---|---|---|
| `return c == 5;` on an `unsigned char` | `-3r`: `sete al; movzx eax,al`. `-4r`, `-5r`: `sete al; and eax,0FFh`. `-5r -os`: `movzx` again | `-3r`: `movzx`. `-4r`: `and eax,0FFh`. Every `-5` cell: a branch (`jne`, `mov eax,1`), no setcc | `and`-form: not `-3`, not 11.0 at `-5`; a `movzx` alone does not prove `-3` (10.x `-os`) |
| 5-dword struct copy | `-3r`, `-4r`, `-4r -ox`: `mov ecx,5` .. `rep movsd` (register moves between). Every `-5r`/`-5s` cell: five `movsd` unrolled | the same split | only the 5-dword size (20-23 bytes with a movsw/movsb tail) separates `-4` from `-5` (10.6 and 11.0 sizes table, 04-10): 2-4 dwords unroll at both, 6 and more use rep at both, except `-os`, which also unrolls 6 and 7 |
| counted loop `for (i = 0; i < n; i++)` | rotated: `jmp` to the bottom test, `jl` back | top-tested: `cmp; jge` out, `jmp` back | 10.x vs 11.0 on the probe, but not decisive in game code (both shapes occur) and gone under `-oneatx` for both |
| sparse switch `{1, 2, 3, 10}` | one ascending compare chain (none found under `-oneatx`) | the same | switch order does not separate the versions; our counter covers `eax`/`al` compares only |
| `-fpi` vs `-fpi87` | identical code (LEDATA and FIXUPP records equal; scratch check, not logged); the `-fpi` object also requests `emu387` (`-fpi87`: `noemu387`) and declares the extern `__init_387_emulator`, which pulls EMU387 in | the same | the linked EMU387 module says some object asked for `-fpi` |
| without `-s` | one `push imm32; call __CHK` per function (7 in the 7-function probe) | the same | each `__CHK` call in game code is one function built without `-s` |
| `-5s` | default libraries `math387s` and `emu387`; no CLIB library is requested under any flag set | the same | a stack-convention build links 3S libraries |
| a function whose last statement calls the function defined right after it in the same file (07-45, our clean-room `45-calib` cases) | 10.6 under `-4r -s -fpi`, `-4r -ot -s -fpi` and `-4r -oneatx -s -fpi`: the call is dropped, so the caller ends with no `ret` or `jmp` and runs into the callee laid out next. With the callee defined first, or only declared extern: a tail `jmp` | not calibrated | a row with no `ret` that runs into a row which is called, tail-jumped to or has its address taken is most likely C ending in a call to that next function, defined right after it in the same unit (`mechanics splits` lists such pairs). Such a pair matches only together: func_00061F30 hit 100% under `-4r -ot` only while func_00061F50's C followed it (F-0005). A negative calibration would not have refuted this reading |

Measured in the game's non-library code with these idioms: [toolchain.md "Evidence"](toolchain.md#evidence) (counts) and ["Flags"](toolchain.md#flags) (what they prove).

## Pitfalls

Things that look equivalent in C but compile differently, and tooling traps.

Compiler wrapper traps, each verified in Phase 4 and handled by `uv run reverseapoc cc` (details in [toolchain.md "wibo"](toolchain.md#wibo)):

- **Environment variables change codegen.** `wcc386` reads its own name as an options variable: `WCC386=-3r` turned the `and`-form byte compare into `movzx` on 10.6 and 11.0. `INCLUDE` changes the header search. docker compose loads `../.env` into the container, so the wrapper builds the child environment from scratch.
- **The NT-hosted compilers target NT by default.** Without `-bt=dos`, `__NT__` is defined and the headers and default libraries take the NT branches. The wrapper always passes `-bt=dos`, and cflags.txt may not override it.
- **A failed compile writes `<stem>.err` into the cwd** (the repo root). The wrapper passes `-fr=` with a path beside the object.
- **`/` starts an option and a space splits the command line.** A forward-slash path became `Invalid option`. The wrapper writes relative backslash paths and refuses paths with a space or a leading `-`. In Git Bash, MSYS also rewrites `-i=` arguments and eats `\\`; run manual compiles with `MSYS_NO_PATHCONV=1`, or through the wrapper.
- **Objects hold absolute paths.** THEADR holds the absolute source path and COMENT class 0xE9 absolute header paths and DOS timestamps, even when the command line was relative, so raw object hashes never agree across host and container. Compare the normalized SHA-1 (all records except THEADR and COMENT 0xE9), which the wrapper prints next to the raw one; it was equal native vs wibo for 10.5, 10.6 and 11.0 (D-03).
- **Identical library bodies.** Equal-length library stubs match each other after masking: CLIB's 18-byte `noefgfmt`/`nomem` stubs look like the C++ `__wcpp_` undefined-member stubs, and C++ `fatalerr` equals the head of CLIB's `__fatal_runtime_error_`. A naive library match "finds" the C++ runtime in both EXEs. `libmatch` keeps such rows `ambiguous` (or resolves them by data, call graph or C-before-C++), and an ambiguous row's publics are candidates, not placements.
- **Declaration order decides far fewer stack slots than it looks.** Measured on our clean-room [`probe/cg_slots.c`](../probe/cg_slots.c) under `-4r -s -fpi` and `-4r -oneatx -s -fpi`, with the same result in both. Address-taken locals and aggregates sort by size, the largest lowest, each padded to 4 and nothing aligned past that, and a local nothing uses takes no slot. Declaration order only breaks ties, and only when the frame has one size, of 1, 2 or 4 bytes (the first declared sits highest). Three or more multi-element arrays do not follow that even alone in a frame of one size: in both cells three `char[4]` or `short[2]` sit at 4, 8, 0 and three `char[2]` at 0, 8, 4, first declared to last, where two `char[4]` and three `int[1]` or `char[1]` keep the rule, and so do three or four `char[4]` declared first with one or two `int` after them in one block (quick 261112-fdx). Nor does an array of 2 bytes beside plain locals, as a rule: `short a; short b; char c[2];` sits at 4, 8, 0, though one `char[2]` declared first keeps the rule beside up to eleven shorts. Nor two arrays beside a later block: `char a[4]; char b[4];` with `int c;` in a block sits at 8, 4, 0, though with an `int` after the two arrays in the top block they keep the rule. `slots.order_is_known` refuses such a frame, some of which hold because no count draws the line, so the search keeps its plain moves there. Ints keep that order across blocks, an earlier block lower, by its place in the source and not its depth; chars and shorts do not. Any other tie leaves declaration order, and locals outside it change how: adding an `int` to three `int[2]` moves the three. Register-candidate scalars ignore declaration and scope, while assignment order, use order, type and loop weight move them. Shorts and chars spilled beside a short or a char in memory ignore declaration too: the exception once read there was the trailing filler of the probe's last function. Spills sort by size too, so they sit above ints and below shorts. On a matched function none of this is a reason to reorder anything: its declarations stay as they are ([ceremonies.md](ceremonies.md#the-one-rule-matched-c-keeps-its-shape)).

Leads from other projects, not yet verified here:

- `wcc386` treats `/` as an option switch and splits paths on spaces ([KKND](https://github.com/Wyrelade/KKND-Decomp)).
- `wcc386` and `wpp386` generate different code for the same source ([Theme Hospital MATCHING.md](https://github.com/matteo-pacini/theme-hospital-decomp/blob/master/docs/MATCHING.md)).

## How to read objdiff output

What a diff line means for OMF-converted Watcom objects, which differences are real and which are artefacts of the conversion.

What Phase 5 established (spike 005, plans 05-17 to 05-19; details in [toolchain.md "Result"](toolchain.md#result)): objdiff-cli pairs code sections by name, so our converted `_TEXT` pairs only with a target `_TEXT` (a target `.text` stays unpaired), and it compares a relocation to an undefined symbol by name and addend only, so the target side carries the exact linker names. Both first matches (UFO2P func_000A3980, TACP func_00055080) score 100.0. A 100.0 is a score, not a match: in the spike's plants a wrong symbol on the 2nd relocation of a `mov dword [abs32], imm32` (its imm32) still scores 100.0. That is the one instruction shape observed, and it is why every match also needs the relocation check below and the whole-EXE SHA-1.

## Relocation rules

How relocations in our compiled object must line up with the LE fixups of the original.

Rules from KKND's build gate, confirmed in Phase 5. The relocation check (SPL-09, `tools/reverseapoc/relocs.py`) implements them independently of objdiff, and together with the whole-EXE SHA-1 it is the match gate. Both first matches (05-18 func_000A3980, 05-19 func_00055080) pass it, and a planted wrong call target fails it (`tests/test_check_real.py`):

- every non-relocated byte identical, and the function length equal (two exceptions, the next two bullets);
- **Trailing filler (07-48, owner ruling: option A).** Our public may be shorter than its row only by the original's trailing Watcom alignment filler, and only when all five conditions hold, checked in this order (`relocs._trailing_filler`): (1) the shortfall is 1 to 15 bytes; (2) the row ends on a 16-byte boundary; (3) no LE fixup field overlaps the tail `[start + our size, end)`; (4) our bytes decode exactly to our size (an instruction start at one of our fixup fields ends the decode as inline data) and our last instruction is terminal (`ret`, `iret` or an unconditional `jmp`); (5) the original's tail decodes exactly to the row end and every instruction is alignment filler in any register (`x86.is_alignment_filler`: `nop`, `mov r, r`, `lea r, [r]` with no index, displacement 0 and no segment override). Why: each original object held one function, and the linker aligned each object's `_TEXT` to 16, so a row can end in up to 15 bytes of filler that our unit never emits (the next function in a unit is an `INCLUDE_ASM` stub that emits nothing). Spike 011 found 32 of 51 converter matches byte-identical once the filler was cut. The rest of the check (bytes, fixups, reverse coverage) then runs over our bytes; land patches our bytes only, so the tail keeps the original bytes and the whole-EXE SHA-1 still decides. `check` reports `bytes ok, N bytes of trailing filler kept` and cuts that row's objdiff target at our length (objdiff scored the real tacp func_0006BEE0 89.6552% over the full row, 100% after the cut). Every other length difference is refused as `length differs: ours N bytes, original M bytes; <the first failing condition's reason>`. Our own sizes do not move: omf2elf still trims only the eax-only `x86.is_filler`;
- **Our own filler past the row (rule 1b, owner ruling 2026-12-08).** The mirror of 07-48: our public may be *longer* than its row only by wcc386's own alignment filler, which `-ot`/`-oneatx` emit before the next function (spike 014 E1: tacp func_000B9F40 is 11 bytes of row, `mov dword [D_x], 1; ret`, and 16 bytes of ours). `relocs._row_surplus` accepts it when all hold, in this order: there is a next row (`check` takes the start of the next functions.csv row of the whole EXE, any unit, any kind); the surplus is at most 15 bytes; the next row starts on a 16-byte boundary; our end is at or before it; no fixup of ours and no LE fixup field lies in the surplus; our bytes decode exactly to the row's length and end in a terminal instruction (`ret`, `iret`, unconditional `jmp`), and no direct branch of ours lands at or past the row end (a branch whose rel32 field is one of our fixups targets a symbol, not our bytes); the surplus decodes exactly to alignment filler (`x86.is_alignment_filler`); and it is byte-identical to the original's bytes at the same addresses. **Filler versus code:** our filler is what lies past the row's end that no instruction of ours can reach (the code before it ends in a terminal instruction, nothing branches into it, no fixup points at it) and that decodes only to the no-op encodings wcc386 pads with (`nop`, `mov r, r`, `lea r, [r + 0]`). Anything else (`inc`, `int3`, a fall-through, a branch target, a fixup) is code and refused. The rest of the check (bytes, fixups, reverse coverage) runs over the row's length; the verdict records `surplus` and judges the row's bytes only, so land patches the row alone and the surplus keeps the original bytes, which the rule proved equal; the whole-EXE SHA-1 still decides, unchanged. objdiff's target row runs to our end (never past the next row), as the original's bytes there equal ours. Measured in the container on spike 014's regate sources: tacp func_000B9F40 and func_000B9F60 (F-0116, `-4r -ot`) pass `check` with objdiff 100% and TACP.EXE splices SHA-1 identical; ufo2p func_000AB5F0's body (F-0127, `-4r -oneatx`) passes with 5 bytes of surplus. A leading jump table's span (the `_padded_table` case) cannot meet these conditions, so it stays refused: the span ends where the head's row starts, so our surplus would lie over the head's code. In func_000AB5F0 the original holds D_000AB5D8 (20 bytes), 4 bytes of filler and the head at 0x000AB5F0, while ours lays the table at `_TEXT+0` and pads 12 bytes to a head at offset 32: the 8 extra bytes map onto the head's first bytes. The original table probably sits 8 bytes past a 16-byte boundary because func_000AB240 comes before it in the same object, and our unit still has that row as `INCLUDE_ASM` (not verified). Accepting it needs a different rule, and that is the owner's call.

- every `call rel32` hits the same function;
- every absolute fixup resolves to the same target as the original LE fixup;
- every LE fixup field inside the row is covered by one of our fixups (reverse coverage), so a constant that happens to equal the raw field cannot pass the byte compare;
- references to local-segment data (string literals) are rejected until data placement is modelled; such data moves to an extern `D_` symbol.

Confirmed rules for jump tables and statics (plan 06-10, D-39; `tools/reverseapoc/check.py` `leading_table` and `own_publics`):

- **A switch with a jump table matches only when the table leads its unit.** wcc386 10.6 puts the table at `_TEXT+0`, before the function's public. `check` pairs it with the unit's data-in-code row (`D_XXXXXXXX` in functions.csv) that sits right before the function's row, and checks the table and the filler up to the function like a function: every entry must land inside that function on the original's case label. When ours has less filler there than the original (07-48b: wcc386 lays the function right after the table, the original object's linker aligned it to 16), the gap passes under 07-48's conditions 1, 2, 3 and 5: at most 15 bytes, the function's row starts on a 16-byte boundary, no LE fixup field in the gap, and the original gap decodes exactly to the function's start and is all alignment filler. A table is data and has no terminal instruction, so condition 4 does not apply (only this span check, `check._head_reloc`, passes `table=True` to `relocs.check_function`), and the table is never landed: land splices the function's row alone, so the table and its gap keep the original bytes. Measured on tacp func_0001E860: a 32-byte table, 8 bytes of original filler, then the function; exact under `-4r -oneatx -s -fpi` once the gap passed. Only that function may jump through the table; another function of the unit that references it is refused. So a switch needs its table row in the same unit, as the unit's first compiled thing (rows marked `INCLUDE_ASM` emit nothing, so they may come before it).
- **A jump table between two publics fails closed.** Each other public of the unit counts only up to its own row's length, so a table after a public belongs to no row and the function that jumps through it is refused. Keep such a function `INCLUDE_ASM` until Phase 7.
- **Name a static after its row: `static <type> func_XXXXXXXX(...)`.** wcc386 emits it as an LPUBDEF `func_XXXXXXXX_`, and its callers call it through an EXTDEF of the same name, which `check` resolves to the row. A static with any other name fails ("a static (LPUBDEF) function, which check cannot pair with a row"); static data fails likewise.
