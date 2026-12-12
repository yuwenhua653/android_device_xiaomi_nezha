"""Pin the 407 UWB implementation's libbase dependency to its matching private provider."""
import hashlib
from pathlib import Path
import struct


PUBLIC = b"libbase.so"
PRIVATE = b"libuwbb.so"
IMPL = "lib64/android.hardware.uwb@impl-qti.so"
PROVIDER = "lib64/" + PRIVATE.decode()
IMPL_SHA = "410043affa1b039a2fb9cdcb5e4acaa31fabd42862976f6f4761a1d79fb42df5"
PROVIDER_SHA = "bb4f192ad7c8585b2715327f4fbb50cedcad242e6a8eaca8576a917670e10934"
FMT = "_ZN3fmt3v117vformatENS0_17basic_string_viewIcEENS0_17basic_format_argsINS0_7contextEEE"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def rename_dynamic_string(raw, expected_sha, tag):
    if digest(raw) != expected_sha:
        raise ValueError("This fixup requires the original OS4.0.7.0.XPACNXM binary")
    eh = struct.unpack_from("<16sHHIQQQIHHHHHH", raw)
    assert eh[0][:7] == b"\x7fELF\x02\x01\x01" and eh[1:3] == (3, 183)
    sections = [struct.unpack_from("<IIQQQQIIQQ", raw, eh[6] + i * eh[11]) for i in range(eh[12])]
    dyn, = [s for s in sections if s[1] == 6]
    strings = sections[dyn[6]]
    assert strings[1] == 3 and len(PUBLIC) == len(PRIVATE)
    offset, = [strings[4] + value for kind, value in struct.iter_unpack("<qQ", raw[dyn[4]:dyn[4]+dyn[5]])
               if kind == tag and value < strings[5] and raw.startswith(PUBLIC + b"\x00", strings[4] + value)]
    assert raw.count(PUBLIC + b"\x00", strings[4], strings[4] + strings[5]) == 1
    assert PRIVATE + b"\x00" not in raw
    return raw[:offset] + PRIVATE + raw[offset+len(PUBLIC):]


def payload(impl, stock_base):
    return {IMPL: rename_dynamic_string(impl, IMPL_SHA, 1),
            PROVIDER: rename_dynamic_string(stock_base, PROVIDER_SHA, 14)}


def fix_extracted(_ctx, file, file_path, *args, **kwargs):
    inputs = {
        Path(IMPL).name: (IMPL_SHA, 1, "a26b2d1695a759ae13011a1ed7b9ef7ea873d2fe60980f1e4f51621ebc1eed0a"),
        PRIVATE.decode(): (PROVIDER_SHA, 14, "9e38cf6f162255323e56604c01e90bb8311f1955fb420647ecc4d24028a63565"),
    }
    original, tag, expected = inputs[file.basename]
    path = Path(file_path)
    before = path.read_bytes()
    if digest(before) == expected:
        return
    after = rename_dynamic_string(before, original, tag)
    assert digest(after) == expected
    path.write_bytes(after)
