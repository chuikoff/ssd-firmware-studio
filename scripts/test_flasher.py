import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import core.flasher as fl


def main():
    s11_dir = fl.get_s11_flasher_dir()
    footer_size = os.path.getsize(os.path.join(s11_dir, "2"))
    pad_64k_size = os.path.getsize(os.path.join(s11_dir, "64k"))

    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "out")
        os.makedirs(out_dir)
        orig_get_output_dir = fl.get_output_dir
        fl.get_output_dir = lambda: out_dir
        try:
            # 1. 1544704-byte S11 image inside a path containing 'Smith' must build fw.exe (not SMI MPTool)
            smith_dir = os.path.join(tmp, "Users", "Smith", "fw")
            os.makedirs(smith_dir)
            fw_long = os.path.join(smith_dir, "SBFM61.2.BIN")
            with open(fw_long, "wb") as f:
                f.write(b"\xAA" * 1544704)

            res_long = fl.prepare_flasher(fw_long, header_type="0t", vendor="Phison")
            head_0t_size = os.path.getsize(os.path.join(s11_dir, "0t"))
            assert res_long["success"] and os.path.basename(res_long["flasher_exe"]) == "fw.exe", res_long
            assert res_long["size_bytes"] == head_0t_size + 1544704 + footer_size, res_long

            # 2. 1479168-byte S11 image uses short stub + 64k pad + footer
            fw_short = os.path.join(tmp, "SBFM01.2.BIN")
            with open(fw_short, "wb") as f:
                f.write(b"\x55" * 1479168)

            res_short = fl.prepare_phison_s11_flasher(fw_short, header_type="0m")
            head_0ms_size = os.path.getsize(os.path.join(s11_dir, "0ms"))
            assert res_short["size_bytes"] == head_0ms_size + 1479168 + pad_64k_size + footer_size, res_short

            # 3. Unsupported binary size raises FlasherError
            bad_fw = os.path.join(tmp, "BAD.BIN")
            with open(bad_fw, "wb") as f:
                f.write(b"\x00" * 1024)
            try:
                fl.prepare_phison_s11_flasher(bad_fw, header_type="0t")
                raise AssertionError("Expected FlasherError for unsupported size")
            except fl.FlasherError:
                pass
        finally:
            fl.get_output_dir = orig_get_output_dir

    print("[OK] All flasher assembly & routing tests passed.")


if __name__ == "__main__":
    main()
