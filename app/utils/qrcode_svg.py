"""Pure-Python ISO/IEC 18004 QR Code SVG generator (Byte mode, ECC Level M, Versions 1-6).

Zero external dependencies — produces razor-sharp scannable vector SVGs for
printed university Student ID cards.
"""
from __future__ import annotations

import hashlib
import hmac

# Version table for ECC Level M: (version, size, total_codewords, ec_per_block, blocks, align_coords)
_VERSIONS = (
    (1, 21, 26, 10, 1, ()),
    (2, 25, 44, 16, 1, (6, 18)),
    (3, 29, 70, 26, 1, (6, 22)),
    (4, 33, 100, 18, 2, (6, 26)),
    (5, 37, 134, 24, 2, (6, 30)),
    (6, 41, 172, 16, 4, (6, 34)),
)

# Precomputed format info bits for ECC Level M (00) + Mask 0 (000) -> 00000 with BCH + XOR 0x5412
_FORMAT_M_MASK0 = 0b101010000010010

# GF(256) tables (primitive poly 0x11d)
_EXP = [0] * 512
_LOG = [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i] = _x
    _LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    return 0 if a == 0 or b == 0 else _EXP[_LOG[a] + _LOG[b]]


def _rs_generator(degree: int) -> list[int]:
    poly = [1]
    for i in range(degree):
        nxt = [0] * (len(poly) + 1)
        g = _EXP[i]
        for j, coef in enumerate(poly):
            nxt[j] ^= coef
            nxt[j + 1] ^= _gf_mul(coef, g)
        poly = nxt
    return poly


def _rs_encode(data: list[int], ec_len: int) -> list[int]:
    gen = _rs_generator(ec_len)
    rem = data + [0] * ec_len
    for i in range(len(data)):
        coef = rem[i]
        if coef != 0:
            for j in range(1, len(gen)):
                rem[i + j] ^= _gf_mul(gen[j], coef)
    return rem[len(data):]


def _encode_data(text: str):
    raw = text.encode("utf-8")
    for ver, size, total_cw, ec_cw, blocks, aligns in _VERSIONS:
        data_cw = total_cw - ec_cw * blocks
        # Byte mode header (4 bits) + length (8 bits for v1-9) + payload
        if len(raw) * 8 + 12 <= data_cw * 8:
            bits: list[int] = [0, 1, 0, 0]  # Byte mode = 0100
            for b in range(7, -1, -1):
                bits.append((len(raw) >> b) & 1)
            for byte in raw:
                for b in range(7, -1, -1):
                    bits.append((byte >> b) & 1)
            # Terminator + byte alignment
            bits.extend([0] * min(4, data_cw * 8 - len(bits)))
            while len(bits) % 8:
                bits.append(0)
            codewords = [sum(bits[i + k] << (7 - k) for k in range(8)) for i in range(0, len(bits), 8)]
            pad = (0xEC, 0x11)
            pi = 0
            while len(codewords) < data_cw:
                codewords.append(pad[pi & 1])
                pi += 1

            # Split into blocks and interleave data + EC codewords
            short_len = data_cw // blocks
            num_long = data_cw % blocks
            num_short = blocks - num_long
            data_blocks: list[list[int]] = []
            ec_blocks: list[list[int]] = []
            pos = 0
            for idx in range(blocks):
                blen = short_len + (1 if idx >= num_short else 0)
                blk = codewords[pos:pos + blen]
                pos += blen
                data_blocks.append(blk)
                ec_blocks.append(_rs_encode(blk, ec_cw))

            stream: list[int] = []
            for i in range(short_len + (1 if num_long else 0)):
                for blk in data_blocks:
                    if i < len(blk):
                        stream.append(blk[i])
            for i in range(ec_cw):
                for blk in ec_blocks:
                    stream.append(blk[i])
            return ver, size, aligns, stream
    raise ValueError("QR payload too long (max 106 bytes).")


def qr_matrix(text: str) -> list[list[bool]]:
    _ver, size, aligns, codewords = _encode_data(text)
    grid: list[list[int]] = [[-1] * size for _ in range(size)]
    func: list[list[bool]] = [[False] * size for _ in range(size)]

    def put(r: int, c: int, val: int) -> None:
        if 0 <= r < size and 0 <= c < size:
            grid[r][c] = val
            func[r][c] = True

    def finder(r0: int, c0: int) -> None:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = r0 + dr, c0 + dc
                if 0 <= r < size and 0 <= c < size:
                    in_outer = 0 <= dr <= 6 and 0 <= dc <= 6
                    on_border = dr in (0, 6) or dc in (0, 6)
                    in_core = 2 <= dr <= 4 and 2 <= dc <= 4
                    put(r, c, 1 if (in_outer and (on_border or in_core)) else 0)

    finder(0, 0)
    finder(0, size - 7)
    finder(size - 7, 0)

    # Alignment patterns
    for ar in aligns:
        for ac in aligns:
            if func[ar][ac]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    put(ar + dr, ac + dc, 1 if max(abs(dr), abs(dc)) in (0, 2) else 0)

    # Timing patterns
    for i in range(8, size - 8):
        if not func[6][i]:
            put(6, i, 1 if i % 2 == 0 else 0)
        if not func[i][6]:
            put(i, 6, 1 if i % 2 == 0 else 0)

    # Dark module & format info reservation
    put(size - 8, 8, 1)
    for i in range(9):
        if not func[8][i]:
            put(8, i, 0)
        if not func[i][8]:
            put(i, 8, 0)
    for i in range(size - 8, size):
        if not func[8][i]:
            put(8, i, 0)
        if not func[i][8]:
            put(i, 8, 0)

    # Place data bits in upward/downward zig-zag columns with Mask 0 ((r + c) % 2 == 0)
    bits = [(cw >> b) & 1 for cw in codewords for b in range(7, -1, -1)]
    bi = 0
    col = size - 1
    up = True
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if up else range(size)
        for r in rows:
            for dc in (0, -1):
                c = col + dc
                if not func[r][c]:
                    bit = bits[bi] if bi < len(bits) else 0
                    bi += 1
                    if (r + c) % 2 == 0:
                        bit ^= 1
                    grid[r][c] = bit
        col -= 2
        up = not up

    # Write 15-bit format string (ECC M, Mask 0)
    fmt_bits = [(_FORMAT_M_MASK0 >> i) & 1 for i in range(14, -1, -1)]
    coords_a = [(8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
                (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)]
    coords_b = [(size - 1, 8), (size - 2, 8), (size - 3, 8), (size - 4, 8), (size - 5, 8),
                (size - 6, 8), (size - 7, 8), (8, size - 8), (8, size - 7), (8, size - 6),
                (8, size - 5), (8, size - 4), (8, size - 3), (8, size - 2), (8, size - 1)]
    for bit, (r, c) in zip(fmt_bits, coords_a):
        grid[r][c] = bit
    for bit, (r, c) in zip(fmt_bits, coords_b):
        grid[r][c] = bit

    return [[bool(cell) for cell in row] for row in grid]


def qr_svg(text: str, *, dark: str = "#0F172A", light: str = "#FFFFFF", quiet: int = 3) -> str:
    mat = qr_matrix(text)
    n = len(mat)
    full = n + quiet * 2
    rects = []
    for r, row in enumerate(mat):
        for c, on in enumerate(row):
            if on:
                rects.append(f'<rect x="{c + quiet}" y="{r + quiet}" width="1" height="1"/>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {full} {full}" shape-rendering="crispEdges">'
        f'<rect width="{full}" height="{full}" fill="{light}"/>'
        f'<g fill="{dark}">{"".join(rects)}</g></svg>'
    )


def qr_png(
    text: str,
    *,
    scale: int = 12,
    quiet: int = 4,
    dark: tuple[int, int, int] = (15, 23, 42),
    light: tuple[int, int, int] = (255, 255, 255),
) -> bytes:
    """Render a crisp RGB PNG QR code using pure Python stdlib (zero external deps)."""
    import struct
    import zlib

    mat = qr_matrix(text)
    n = len(mat)
    full = n + quiet * 2
    px = max(4, int(scale))
    size = full * px
    dark_px = bytes(dark)
    light_px = bytes(light)
    blank_row = b"\x00" + (light_px * size)

    raw_rows: list[bytes] = [blank_row] * (quiet * px)
    for row in mat:
        line = bytearray([0])
        line.extend(light_px * (quiet * px))
        for on in row:
            line.extend((dark_px if on else light_px) * px)
        line.extend(light_px * (quiet * px))
        row_bytes = bytes(line)
        for _ in range(px):
            raw_rows.append(row_bytes)
    raw_rows.extend([blank_row] * (quiet * px))

    def _chunk(ctype: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    idat = zlib.compress(b"".join(raw_rows), level=6)
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")


def student_card_png(payload: str, student_number: str = "") -> bytes:
    """Render a sleek dark-navy framed VAI Lecture Attendance Card PNG (pure Python stdlib)."""
    import struct
    import zlib

    W, H = 680, 420
    buf = bytearray(W * H * 3)

    # Fill background with subtle deep-navy vertical gradient
    for y in range(H):
        t = y / max(1, H - 1)
        r = int(11 + 8 * t)
        g = int(18 + 14 * t)
        b = int(34 + 22 * t)
        row_start = y * W * 3
        buf[row_start:row_start + W * 3] = bytes((r, g, b)) * W

    def rect(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int]) -> None:
        cx0, cy0 = max(0, x0), max(0, y0)
        cx1, cy1 = min(W, x1), min(H, y1)
        if cx1 <= cx0 or cy1 <= cy0:
            return
        span = bytes(col) * (cx1 - cx0)
        for yy in range(cy0, cy1):
            idx = (yy * W + cx0) * 3
            buf[idx:idx + len(span)] = span

    def draw_line(x0: int, y0: int, x1: int, y1: int, thickness: int, col: tuple[int, int, int]) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        half = thickness // 2
        for i in range(steps + 1):
            px = int(x0 + (x1 - x0) * i / steps)
            py = int(y0 + (y1 - y0) * i / steps)
            rect(px - half, py - half, px + half + 1, py + half + 1, col)

    cyan = (56, 189, 248)
    slate_hi = (30, 41, 59)
    border = (51, 65, 85)
    white = (255, 255, 255)
    dark_qr = (15, 23, 42)
    emerald = (52, 211, 153)

    # Outer sleek border & top header band
    rect(16, 16, W - 16, 20, cyan)
    rect(16, 20, W - 16, 86, slate_hi)
    rect(16, 86, W - 16, 88, border)
    rect(16, 16, 18, H - 16, border)
    rect(W - 18, 16, W - 16, H - 16, border)
    rect(16, H - 18, W - 16, H - 16, border)

    # Geometric VAI Brand Mark (top-left)
    draw_line(48, 36, 66, 70, 6, white)
    draw_line(66, 70, 84, 36, 6, white)
    draw_line(94, 70, 112, 36, 6, cyan)
    draw_line(112, 36, 130, 70, 6, cyan)
    draw_line(144, 36, 144, 70, 6, emerald)

    # Accent pill on top-right
    rect(W - 150, 42, W - 44, 66, (14, 165, 233))
    rect(W - 148, 44, W - 46, 64, (15, 23, 42))
    rect(W - 134, 51, W - 128, 57, emerald)

    # Crisp large white QR card frame (centered-left / prominent)
    mat = qr_matrix(payload)
    n = len(mat)
    quiet = 3
    full = n + quiet * 2
    cell = max(6, min(9, 250 // full))
    qr_box = full * cell
    qx = (W - qr_box) // 2
    qy = 116
    rect(qx - 14, qy - 14, qx + qr_box + 14, qy + qr_box + 14, cyan)
    rect(qx - 11, qy - 11, qx + qr_box + 11, qy + qr_box + 11, white)
    for r, row in enumerate(mat):
        for c, on in enumerate(row):
            if on:
                xx = qx + (c + quiet) * cell
                yy = qy + (r + quiet) * cell
                rect(xx, yy, xx + cell, yy + cell, dark_qr)

    # Bottom accent bar
    rect(18, H - 46, W - 18, H - 18, slate_hi)
    rect(W // 2 - 90, H - 34, W // 2 + 90, H - 30, cyan)

    # Encode RGB PNG
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(buf[y * stride:(y + 1) * stride])

    def _chunk(ctype: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")


def student_qr_payload(student_number: str, secret: str = "VAI-QR-KEY") -> str:
    """Compact signed QR payload: ``VAI:STU:<student_number>:<8-char-tag>``."""
    num = student_number.strip()
    tag = hmac.new(secret.encode("utf-8"), num.encode("utf-8"), hashlib.sha256).hexdigest()[:8].upper()
    return f"VAI:STU:{num}:{tag}"


def parse_student_qr(raw: str, secret: str = "VAI-QR-KEY", *, allow_legacy_fallback: bool = True) -> tuple[str | None, bool]:
    """Return ``(student_number, signature_ok)``.

    Accepts signed VAI cards (``VAI:STU:<num>:<tag>``) verified with the
    active ``secret`` (plus optional legacy fallback ``VAI-QR-KEY`` for
    attendance scanning of previously printed cards) as well as plain IDs.
    """
    txt = (raw or "").strip()
    if not txt:
        return None, False
    if txt.upper().startswith("VAI:STU:"):
        parts = txt.split(":")
        if len(parts) != 4:
            return None, False
        num, tag = parts[2].strip(), parts[3].strip().upper()
        keys = (secret, "VAI-QR-KEY") if allow_legacy_fallback else (secret,)
        for key in keys:
            expected = hmac.new(key.encode("utf-8"), num.encode("utf-8"), hashlib.sha256).hexdigest()[:8].upper()
            if hmac.compare_digest(tag, expected):
                return num, True
        return num, False
    return txt, True
