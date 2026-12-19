import 'dart:ffi' as ffi;
import 'dart:io';
import 'dart:typed_data';
import 'package:bip32/bip32.dart' as bip32;
import 'package:bip39/bip39.dart' as bip39;
import 'package:ffi/ffi.dart';
import 'package:pointycastle/digests/sha3.dart';

/// NIST FIPS 204 ML-DSA profiles used by Trust Vault, backed by OpenSSL 3.5 libcrypto via dart:ffi.
/// - mlDsa44: Solana mainnet transaction signing per SIMD-0759 (pk: 1312 B, sig: 2420 B)
/// - mlDsa65: Governance attestation & AuditChain records (pk: 1952 B, sig: 3309 B)
enum PqAlgorithmProfile {
  mlDsa44(
    nistName: 'ML-DSA-44',
    purpose: 'solana_mainnet_simd_0759',
    derivationPath: "m/44'/501'/759'/0/0",
    publicKeyBytes: 1312,
    signatureBytes: 2420,
  ),
  mlDsa65(
    nistName: 'ML-DSA-65',
    purpose: 'governance_attestation_auditchain',
    derivationPath: "m/44'/501'/759'/1/0",
    publicKeyBytes: 1952,
    signatureBytes: 3309,
  );

  const PqAlgorithmProfile({
    required this.nistName,
    required this.purpose,
    required this.derivationPath,
    required this.publicKeyBytes,
    required this.signatureBytes,
  });

  final String nistName;
  final String purpose;
  final String derivationPath;
  final int publicKeyBytes;
  final int signatureBytes;
}

class PqPublicKey {
  const PqPublicKey({
    required this.profile,
    required this.derivationPath,
    required this.publicKeyBytes,
    required this.fingerprintSha3,
  });

  final PqAlgorithmProfile profile;
  final String derivationPath;
  final Uint8List publicKeyBytes;
  final String fingerprintSha3;

  String get publicKeyHex =>
      publicKeyBytes.map((b) => b.toRadixString(16).padLeft(2, '0')).join();

  Map<String, dynamic> toJson() => {
        'algorithm': profile.nistName,
        'purpose': profile.purpose,
        'derivation_path': derivationPath,
        'public_key_length': publicKeyBytes.length,
        'fingerprint_sha3': fingerprintSha3,
      };
}

class PqDualKeyBundle {
  const PqDualKeyBundle({
    required this.solanaTxKey44,
    required this.governanceKey65,
  });

  final PqPublicKey solanaTxKey44;
  final PqPublicKey governanceKey65;
}

class PqSignature {
  const PqSignature({
    required this.profile,
    required this.signatureBytes,
    required this.signerFingerprint,
  });

  final PqAlgorithmProfile profile;
  final Uint8List signatureBytes;
  final String signerFingerprint;
}

typedef _PkFromSeedNative = ffi.Int32 Function(
  ffi.Pointer<Utf8>,
  ffi.Pointer<ffi.Uint8>,
  ffi.Pointer<ffi.Uint8>,
  ffi.Pointer<ffi.Size>,
);
typedef _PkFromSeedDart = int Function(
  ffi.Pointer<Utf8>,
  ffi.Pointer<ffi.Uint8>,
  ffi.Pointer<ffi.Uint8>,
  ffi.Pointer<ffi.Size>,
);

typedef _SignNative = ffi.Int32 Function(
  ffi.Pointer<Utf8>,
  ffi.Pointer<ffi.Uint8>,
  ffi.Pointer<ffi.Uint8>,
  ffi.Size,
  ffi.Pointer<ffi.Uint8>,
  ffi.Pointer<ffi.Size>,
);
typedef _SignDart = int Function(
  ffi.Pointer<Utf8>,
  ffi.Pointer<ffi.Uint8>,
  ffi.Pointer<ffi.Uint8>,
  int,
  ffi.Pointer<ffi.Uint8>,
  ffi.Pointer<ffi.Size>,
);

typedef _VerifyNative = ffi.Int32 Function(
  ffi.Pointer<Utf8>,
  ffi.Pointer<ffi.Uint8>,
  ffi.Size,
  ffi.Pointer<ffi.Uint8>,
  ffi.Size,
  ffi.Pointer<ffi.Uint8>,
  ffi.Size,
);
typedef _VerifyDart = int Function(
  ffi.Pointer<Utf8>,
  ffi.Pointer<ffi.Uint8>,
  int,
  ffi.Pointer<ffi.Uint8>,
  int,
  ffi.Pointer<ffi.Uint8>,
  int,
);

/// Real NIST FIPS 204 ML-DSA-44 and ML-DSA-65 module via OpenSSL 3.5 native FFI.
class PostQuantumModule {
  PostQuantumModule({String? nativeLibraryPath})
      : _lib = ffi.DynamicLibrary.open(nativeLibraryPath ?? _resolveLibraryPath()) {
    _pkFromSeed = _lib.lookupFunction<_PkFromSeedNative, _PkFromSeedDart>(
      'tv_mldsa_public_key_from_seed',
    );
    _sign = _lib.lookupFunction<_SignNative, _SignDart>('tv_mldsa_sign');
    _verify = _lib.lookupFunction<_VerifyNative, _VerifyDart>('tv_mldsa_verify');
  }

  final ffi.DynamicLibrary _lib;
  late final _PkFromSeedDart _pkFromSeed;
  late final _SignDart _sign;
  late final _VerifyDart _verify;

  static String _resolveLibraryPath() {
    final candidates = [
      'native/libtrustvault_mldsa.so',
      'packages/trust_vault_core/native/libtrustvault_mldsa.so',
      '/workspace/trust-vault/trust_vault_core/native/libtrustvault_mldsa.so',
    ];
    for (final path in candidates) {
      if (File(path).existsSync()) return path;
    }
    throw StateError(
      'Native FIPS 204 ML-DSA library libtrustvault_mldsa.so not found.',
    );
  }

  PqDualKeyBundle deriveDualProfile(String mnemonic) {
    if (!bip39.validateMnemonic(mnemonic)) {
      throw ArgumentError('Invalid BIP-39 mnemonic phrase.');
    }
    return PqDualKeyBundle(
      solanaTxKey44: derivePublicKey(mnemonic, PqAlgorithmProfile.mlDsa44),
      governanceKey65: derivePublicKey(mnemonic, PqAlgorithmProfile.mlDsa65),
    );
  }

  Uint8List _deriveSeed32(String mnemonic, PqAlgorithmProfile profile) {
    final seed = bip39.mnemonicToSeed(mnemonic);
    try {
      final root = bip32.BIP32.fromSeed(seed);
      final child = root.derivePath(profile.derivationPath);
      return Uint8List.fromList(child.privateKey!);
    } finally {
      seed.fillRange(0, seed.length, 0);
    }
  }

  PqPublicKey derivePublicKey(String mnemonic, PqAlgorithmProfile profile) {
    final seed32 = _deriveSeed32(mnemonic, profile);
    final algPtr = profile.nistName.toNativeUtf8();
    final seedPtr = calloc<ffi.Uint8>(32);
    final pkPtr = calloc<ffi.Uint8>(profile.publicKeyBytes);
    final pkLenPtr = calloc<ffi.Size>(1);
    try {
      seedPtr.asTypedList(32).setAll(0, seed32);
      pkLenPtr.value = profile.publicKeyBytes;

      final rc = _pkFromSeed(algPtr, seedPtr, pkPtr, pkLenPtr);
      if (rc != 0) {
        throw StateError('OpenSSL FIPS-204 ${profile.nistName} keygen failed (rc=$rc).');
      }
      final pkLen = pkLenPtr.value;
      final pkBytes = Uint8List.fromList(pkPtr.asTypedList(pkLen));
      final sha3 = SHA3Digest(256);
      final fpBytes = sha3.process(pkBytes);
      final fpHex = fpBytes.map((b) => b.toRadixString(16).padLeft(2, '0')).join();
      return PqPublicKey(
        profile: profile,
        derivationPath: profile.derivationPath,
        publicKeyBytes: pkBytes,
        fingerprintSha3: fpHex,
      );
    } finally {
      seed32.fillRange(0, seed32.length, 0);
      seedPtr.asTypedList(32).fillRange(0, 32, 0);
      calloc.free(algPtr);
      calloc.free(seedPtr);
      calloc.free(pkPtr);
      calloc.free(pkLenPtr);
    }
  }

  PqSignature signMessage({
    required String mnemonic,
    required PqAlgorithmProfile profile,
    required Uint8List message,
  }) {
    final pubKey = derivePublicKey(mnemonic, profile);
    final seed32 = _deriveSeed32(mnemonic, profile);
    final algPtr = profile.nistName.toNativeUtf8();
    final seedPtr = calloc<ffi.Uint8>(32);
    final msgPtr = calloc<ffi.Uint8>(message.isEmpty ? 1 : message.length);
    final sigPtr = calloc<ffi.Uint8>(profile.signatureBytes);
    final sigLenPtr = calloc<ffi.Size>(1);
    try {
      seedPtr.asTypedList(32).setAll(0, seed32);
      if (message.isNotEmpty) {
        msgPtr.asTypedList(message.length).setAll(0, message);
      }
      sigLenPtr.value = profile.signatureBytes;

      final rc = _sign(algPtr, seedPtr, msgPtr, message.length, sigPtr, sigLenPtr);
      if (rc != 0) {
        throw StateError('OpenSSL FIPS-204 ${profile.nistName} sign failed (rc=$rc).');
      }
      final sigBytes = Uint8List.fromList(sigPtr.asTypedList(sigLenPtr.value));
      return PqSignature(
        profile: profile,
        signatureBytes: sigBytes,
        signerFingerprint: pubKey.fingerprintSha3,
      );
    } finally {
      seed32.fillRange(0, seed32.length, 0);
      seedPtr.asTypedList(32).fillRange(0, 32, 0);
      calloc.free(algPtr);
      calloc.free(seedPtr);
      calloc.free(msgPtr);
      calloc.free(sigPtr);
      calloc.free(sigLenPtr);
    }
  }

  bool verifySignature({
    required PqPublicKey publicKey,
    required Uint8List message,
    required PqSignature signature,
  }) {
    if (publicKey.profile != signature.profile) return false;
    final algPtr = publicKey.profile.nistName.toNativeUtf8();
    final pkPtr = calloc<ffi.Uint8>(publicKey.publicKeyBytes.length);
    final msgPtr = calloc<ffi.Uint8>(message.isEmpty ? 1 : message.length);
    final sigPtr = calloc<ffi.Uint8>(signature.signatureBytes.length);
    try {
      pkPtr.asTypedList(publicKey.publicKeyBytes.length).setAll(0, publicKey.publicKeyBytes);
      if (message.isNotEmpty) {
        msgPtr.asTypedList(message.length).setAll(0, message);
      }
      sigPtr.asTypedList(signature.signatureBytes.length).setAll(0, signature.signatureBytes);

      final rc = _verify(
        algPtr,
        pkPtr,
        publicKey.publicKeyBytes.length,
        msgPtr,
        message.length,
        sigPtr,
        signature.signatureBytes.length,
      );
      return rc == 1;
    } finally {
      calloc.free(algPtr);
      calloc.free(pkPtr);
      calloc.free(msgPtr);
      calloc.free(sigPtr);
    }
  }
}
