"""OpenSSL 3.5 NIST FIPS 204 ML-DSA-44 & ML-DSA-65 ctypes wrapper."""
from __future__ import annotations

import ctypes
from pathlib import Path

_DEFAULT_LIB = (
    Path(__file__).resolve().parents[1]
    / "trust_vault_core"
    / "native"
    / "libtrustvault_mldsa.so"
)

_SIZES = {
    "ML-DSA-44": (1312, 2420),
    "ML-DSA-65": (1952, 3309),
}


class MlDsaFfi:
    def __init__(self, lib_path: Path | None = None) -> None:
        path = lib_path or _DEFAULT_LIB
        if not path.exists():
            raise FileNotFoundError(f"Native ML-DSA library not found: {path}")
        self._lib = ctypes.CDLL(str(path))
        self._lib.tv_mldsa_public_key_from_seed.argtypes = [
            ctypes.c_char_p,
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.tv_mldsa_sign.argtypes = [
            ctypes.c_char_p,
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_size_t,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.tv_mldsa_verify.argtypes = [
            ctypes.c_char_p,
            ctypes.c_void_p,
            ctypes.c_size_t,
            ctypes.c_void_p,
            ctypes.c_size_t,
            ctypes.c_void_p,
            ctypes.c_size_t,
        ]

    def public_key_from_seed(self, alg: str, seed32: bytes) -> bytes:
        pk_size, _ = _SIZES[alg]
        if len(seed32) != 32:
            raise ValueError("seed32 must be 32 bytes")
        pk_buf = (ctypes.c_uint8 * pk_size)()
        pk_len = ctypes.c_size_t(pk_size)
        rc = self._lib.tv_mldsa_public_key_from_seed(
            alg.encode(), seed32, pk_buf, ctypes.byref(pk_len)
        )
        if rc != 0:
            raise RuntimeError(f"ML-DSA public key derivation failed: rc={rc}")
        return bytes(pk_buf[: pk_len.value])

    def sign(self, alg: str, seed32: bytes, message: bytes) -> bytes:
        _, sig_size = _SIZES[alg]
        sig_buf = (ctypes.c_uint8 * sig_size)()
        sig_len = ctypes.c_size_t(sig_size)
        rc = self._lib.tv_mldsa_sign(
            alg.encode(), seed32, message, len(message), sig_buf, ctypes.byref(sig_len)
        )
        if rc != 0:
            raise RuntimeError(f"ML-DSA sign failed: rc={rc}")
        return bytes(sig_buf[: sig_len.value])

    def verify(self, alg: str, public_key: bytes, message: bytes, signature: bytes) -> bool:
        rc = self._lib.tv_mldsa_verify(
            alg.encode(),
            public_key,
            len(public_key),
            message,
            len(message),
            signature,
            len(signature),
        )
        return rc == 1
