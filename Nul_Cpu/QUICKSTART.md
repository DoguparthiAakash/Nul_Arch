# Glacier Computing - Quick Reference

## 🚀 Run Simulators

```bash
# Basic CPU
python3 glacier_isa_simulator.py

# Fusion (CPU+GPU+NPU)
python3 glacier_fusion_sim.py

# Fusion Pro (+TPU)
python3 glacier_fusion_pro_sim.py

# Fusion Ultra (full features)
python3 glacier_fusion_ultra_sim.py

# SDK Demo
python3 glacier_sdk.py

# Run all tests
./run_tests.sh
```

## 📊 Product Specs

| Product | CPU | GPU | NPU | TPU | AI | Price |
|---------|-----|-----|-----|-----|-----|-------|
| XT | 1 | - | - | - | - | $49 |
| Fusion | 2P+2E | 4 | 4 | - | 8 | $299 |
| Pro | 2P+2E | 4 | 4 | 4 | 48 | $399 |
| Ultra | 4P+6E | 40 | 16 | 8 | **320** | $999 |

## 📁 Key Files

- `README.md` - Product lineup
- `DEVELOPMENTS.md` - Latest updates
- `DEVELOPMENT_SUMMARY.md` - Quick summary
- `glacier_sdk.py` - Developer API
- `run_tests.sh` - Test suite

## 🎯 Performance

**Glacier Fusion Ultra**:
- CPU: CPU perf not measured
- GPU: 10 TFLOPS
- AI: **320 TOPS**
- Memory: 32GB HBM3 (1 TB/s)
- Price: **$999**

## ✅ Status

All systems operational! 🚀
