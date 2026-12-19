import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.detector import parse_raw_report


def main():
    smi_log = """v0.569a
Drive: 4(ATA)
Model: R5SL480G
Fw   : T0724A0
From smart : [SMI2258XT] [T0724A0 00] [HYNV4]
Controller : SM2258   bufferless
FlashID: 0xad,0x5e,0x29,0x22,0x10,0x90,0x0,0x0 - Hynix 3dv4-72L TLC
"""
    res_smi = parse_raw_report(smi_log)
    assert res_smi and res_smi["vendor"] == "Silicon Motion", res_smi
    assert res_smi["controller"] == "SM2258XT", res_smi
    assert res_smi["fw_version"] == "T0724A0", res_smi

    maxio_log = """v0.271a
Drive: 2(ATA)
Model: SSD 128GB
Fw   : V0918A0
Controller : MAS0902
FlashID: 0xec,0x1e,0x98,0x3f,0x84,0xcf,0x0,0x0 - Samsung 3dv4-64L TLC
NAND string : K9AFGD8H0M
"""
    res_maxio = parse_raw_report(maxio_log)
    assert res_maxio and res_maxio["vendor"] == "Maxio", res_maxio
    assert res_maxio["controller"] == "MAS0902", res_maxio
    assert res_maxio["nand_part"] == "K9AFGD8H0M", res_maxio

    phison_log = """v0.845a
Drive: 1(ATA)
Model: Smartbuy 240GB
S11fw : SBFM61.2
Controller : PS3111
FlashID: 0x98,0x3c,0x98,0xb3,0x76,0x72,0x0,0x0 - Toshiba 64L BiCS3 TLC
"""
    res_phison = parse_raw_report(phison_log)
    assert res_phison and res_phison["vendor"] == "Phison", res_phison
    assert res_phison["controller"] == "PS3111-S11", res_phison
    assert res_phison["fw_version"] == "SBFM61.2", res_phison

    phison_hynix_log = """v0.845a
Drive: 1(ATA)
Model: SSD 120GB
S11fw : SBFM51.2
Controller : PS3111
FlashID: 0xad,0x5e,0x29,0x22,0x10,0x90,0x0,0x0 - Hynix HY3D-V4 TLC
"""
    res_phison_hynix = parse_raw_report(phison_hynix_log)
    assert res_phison_hynix and res_phison_hynix["vendor"] == "Phison", res_phison_hynix
    assert res_phison_hynix["controller"] == "PS3111-S11", res_phison_hynix

    print("[OK] All parse_raw_report vendor tests passed.")


if __name__ == "__main__":
    main()
