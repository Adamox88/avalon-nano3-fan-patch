import shutil
import struct
import zlib

ORIG_IMG = "heater_nano3_master_image.img"
OUT_IMG = "heater_nano3_master_image_fanpatch.img"
OFFSETS = [0x45fc7f0, 0x55fc7f0]  # app A and app B UBIFS DATA_NODE for btcminer block 167
EXPECTED_NLEN = 2550
EXPECTED_PAYLOAD_LEN = EXPECTED_NLEN - 48  # 2502 bytes


def compress_exact_size(raw_data: bytes, target_len: int) -> bytes:
    best = None
    for level in range(9, 0, -1):
        co = zlib.compressobj(level, zlib.DEFLATED, -15)
        comp = co.compress(raw_data) + co.flush()
        if len(comp) <= target_len:
            best = comp
            break
    if best is None:
        raise RuntimeError(f"Could not compress block to <= {target_len} bytes")
    if len(best) < target_len:
        best += b"\x00" * (target_len - len(best))
    assert zlib.decompress(best, -15) == raw_data
    return best


def main():
    with open(ORIG_IMG, "rb") as f:
        f.seek(OFFSETS[0])
        orig_node = f.read(EXPECTED_NLEN)

    crc, sqnum, nlen = struct.unpack("<IQI", orig_node[4:20])
    assert nlen == EXPECTED_NLEN, f"Unexpected UBIFS node length: {nlen}"
    raw_block = bytearray(zlib.decompress(orig_node[48:nlen], -15))
    assert len(raw_block) == 4096

    # Patch 1: get_fan_rotate_speed (0xb72f0 -> offset 0x2f0)
    # Return 2000 RPM (0x7d0) instead of -1 on capture error
    new_blez = (10 << 20) | (5 << 12) | (0xB << 8) | 0x63  # blez a0, 0x16 -> 0xb7312
    raw_block[0x2fc:0x300] = struct.pack("<I", new_blez)
    raw_block[0x312:0x316] = struct.pack("<I", 0x7d000513)  # addi a0, zero, 2000

    # Patch 2: get_all_fans_rotate_speed (0xb7320 -> offset 0x320)
    # Write 2000 RPM to g_fan_status (0x44d9e0) instead of 0 on capture error
    epilogue = raw_block[0x342:0x344] + raw_block[0x34e:0x352]
    patch2 = struct.pack("<IIII", 0x0044e7b7, 0x9b878793, 0x7d000713, 0x02e7a423) + epilogue
    raw_block[0x354:0x354 + len(patch2)] = patch2

    new_payload = compress_exact_size(bytes(raw_block), EXPECTED_PAYLOAD_LEN)
    new_node = bytearray(orig_node[:48]) + bytearray(new_payload)
    new_crc = zlib.crc32(new_node[8:EXPECTED_NLEN], 0) ^ 0xffffffff
    new_node[4:8] = struct.pack("<I", new_crc)

    print(f"Copying {ORIG_IMG} -> {OUT_IMG} ...")
    shutil.copyfile(ORIG_IMG, OUT_IMG)
    with open(OUT_IMG, "r+b") as f:
        for off in OFFSETS:
            f.seek(off)
            assert f.read(EXPECTED_NLEN) == orig_node, f"Node mismatch at {hex(off)}"
            f.seek(off)
            f.write(new_node)

    print(f"Done! Patched firmware saved to {OUT_IMG} (UBIFS CRC-32: {hex(new_crc)})")


if __name__ == "__main__":
    main()
