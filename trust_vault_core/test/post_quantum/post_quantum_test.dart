import 'dart:convert';
import 'dart:typed_data';
import 'package:flutter_test/flutter_test.dart';
import 'package:trust_vault_core/trust_vault_core.dart';

void main() {
  const testMnemonicA =
      'abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about';
  const testMnemonicB =
      'legal winner thank year wave sausage worth useful legal winner thank yellow';

  group('Prompt 3 — Real NIST FIPS 204 ML-DSA-44 & ML-DSA-65 (OpenSSL 3.5 FFI)', () {
    test('one BIP-39 recovery phrase yields real ML-DSA-44 tx key and ML-DSA-65 governance key with real sign/verify', () {
      final pq = PostQuantumModule();
      final bundleA = pq.deriveDualProfile(testMnemonicA);
      final bundleARepeat = pq.deriveDualProfile(testMnemonicA);
      final bundleB = pq.deriveDualProfile(testMnemonicB);

      final k44 = bundleA.solanaTxKey44;
      final k65 = bundleA.governanceKey65;

      // Distinct profiles & exact FIPS-204 key lengths
      expect(k44.profile, equals(PqAlgorithmProfile.mlDsa44));
      expect(k65.profile, equals(PqAlgorithmProfile.mlDsa65));
      expect(k44.publicKeyBytes.length, equals(1312));
      expect(k65.publicKeyBytes.length, equals(1952));

      // Distinct BIP-44 indexes
      expect(k44.derivationPath, equals("m/44'/501'/759'/0/0"));
      expect(k65.derivationPath, equals("m/44'/501'/759'/1/0"));
      expect(k44.derivationPath, isNot(equals(k65.derivationPath)));

      // Deterministic derivation from the same recovery phrase
      expect(k44.publicKeyBytes, equals(bundleARepeat.solanaTxKey44.publicKeyBytes));
      expect(k65.publicKeyBytes, equals(bundleARepeat.governanceKey65.publicKeyBytes));

      // Different recovery phrase yields different keys
      expect(k44.fingerprintSha3, isNot(equals(bundleB.solanaTxKey44.fingerprintSha3)));
      expect(k65.fingerprintSha3, isNot(equals(bundleB.governanceKey65.fingerprintSha3)));

      // Real ML-DSA-44 signing & verification (Solana SIMD-0759)
      final solMsg = Uint8List.fromList(utf8.encode('solana:mainnet:simd-0759:tx1'));
      final solTampered = Uint8List.fromList(utf8.encode('solana:mainnet:simd-0759:tx2'));
      final sig44 = pq.signMessage(
        mnemonic: testMnemonicA,
        profile: PqAlgorithmProfile.mlDsa44,
        message: solMsg,
      );
      expect(sig44.signatureBytes.length, equals(2420));
      expect(pq.verifySignature(publicKey: k44, message: solMsg, signature: sig44), isTrue);
      expect(pq.verifySignature(publicKey: k44, message: solTampered, signature: sig44), isFalse);
      expect(pq.verifySignature(publicKey: bundleB.solanaTxKey44, message: solMsg, signature: sig44), isFalse);
      expect(pq.verifySignature(publicKey: k65, message: solMsg, signature: sig44), isFalse);

      // Flipping a single byte in the ML-DSA-44 signature must fail verification
      final corrupted44Bytes = Uint8List.fromList(sig44.signatureBytes);
      corrupted44Bytes[42] ^= 0x01;
      final corrupted44 = PqSignature(
        profile: PqAlgorithmProfile.mlDsa44,
        signatureBytes: corrupted44Bytes,
        signerFingerprint: sig44.signerFingerprint,
      );
      expect(pq.verifySignature(publicKey: k44, message: solMsg, signature: corrupted44), isFalse);

      // Real ML-DSA-65 signing & verification (Governance / AuditChain)
      final govMsg = Uint8List.fromList(utf8.encode('auditchain:attestation:v1'));
      final govTampered = Uint8List.fromList(utf8.encode('auditchain:attestation:v2'));
      final sig65 = pq.signMessage(
        mnemonic: testMnemonicA,
        profile: PqAlgorithmProfile.mlDsa65,
        message: govMsg,
      );
      expect(sig65.signatureBytes.length, equals(3309));
      expect(pq.verifySignature(publicKey: k65, message: govMsg, signature: sig65), isTrue);
      expect(pq.verifySignature(publicKey: k65, message: govTampered, signature: sig65), isFalse);
      expect(pq.verifySignature(publicKey: bundleB.governanceKey65, message: govMsg, signature: sig65), isFalse);
      expect(pq.verifySignature(publicKey: k44, message: govMsg, signature: sig65), isFalse);
    });
  });
}
