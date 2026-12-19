import 'dart:convert';
import 'dart:typed_data';
import 'package:crypto/crypto.dart' as dart_crypto;
import 'package:flutter/services.dart';
import 'package:http/http.dart' as http;
import '../models/wallet_account.dart';

enum HardwareSignerBackend { iosSecureEnclave, androidKeystore }

/// Signed transaction payload transmitted to the backend relay.
/// Contains only public metadata and the hardware-produced signature — never private key material.
class SignedTransactionEnvelope {
  const SignedTransactionEnvelope({
    required this.chain,
    required this.signerBackend,
    required this.publicKeyHex,
    required this.payloadDigestHex,
    required this.signatureHex,
    required this.signedAtUtc,
  });

  final ChainType chain;
  final HardwareSignerBackend signerBackend;
  final String publicKeyHex;
  final String payloadDigestHex;
  final String signatureHex;
  final String signedAtUtc;

  Map<String, dynamic> toJson() => {
        'chain': chain.name,
        'signer_backend': signerBackend.name,
        'public_key_hex': publicKeyHex,
        'payload_digest_hex': payloadDigestHex,
        'signature_hex': signatureHex,
        'signed_at_utc': signedAtUtc,
      };
}

/// Abstract device-side signer. Implementations invoke iOS Secure Enclave or Android Keystore.
abstract class HardwareSigner {
  HardwareSignerBackend get backend;

  Future<SignedTransactionEnvelope> signTransaction({
    required ChainType chain,
    required String keyAlias,
    required String publicKeyHex,
    required Uint8List unsignedTxBytes,
  });
}

/// Platform MethodChannel-backed signer for iOS Secure Enclave and Android Keystore.
class PlatformHardwareSigner implements HardwareSigner {
  PlatformHardwareSigner({
    required this.backend,
    MethodChannel? channel,
  }) : _channel = channel ??
            MethodChannel(
              backend == HardwareSignerBackend.iosSecureEnclave
                  ? 'com.trustvault.signer/secure_enclave'
                  : 'com.trustvault.signer/android_keystore',
            );

  @override
  final HardwareSignerBackend backend;
  final MethodChannel _channel;

  @override
  Future<SignedTransactionEnvelope> signTransaction({
    required ChainType chain,
    required String keyAlias,
    required String publicKeyHex,
    required Uint8List unsignedTxBytes,
  }) async {
    final digestHex = dart_crypto.sha256.convert(unsignedTxBytes).toString();
    final sigHex = await _channel.invokeMethod<String>('signDigest', {
      'keyAlias': keyAlias,
      'digestHex': digestHex,
      'chain': chain.name,
      'requireHardwareBacked': true,
    });
    if (sigHex == null || sigHex.isEmpty) {
      throw StateError('Hardware signer returned an empty signature.');
    }
    return SignedTransactionEnvelope(
      chain: chain,
      signerBackend: backend,
      publicKeyHex: publicKeyHex,
      payloadDigestHex: digestHex,
      signatureHex: sigHex,
      signedAtUtc: DateTime.now().toUtc().toIso8601String(),
    );
  }
}

/// Relay client that forwards only signed transactions to the backend server.
class NonCustodialRelayClient {
  NonCustodialRelayClient({
    required this.endpoint,
    required http.Client httpClient,
  }) : _httpClient = httpClient;

  final Uri endpoint;
  final http.Client _httpClient;

  static const _forbiddenFieldFragments = [
    'private',
    'secret',
    'mnemonic',
    'seed',
    'xprv',
    'privkey',
  ];

  /// Guardrail ensuring outbound JSON never carries private key fields.
  static void assertNoKeyMaterial(Map<String, dynamic> payload) {
    final serialized = jsonEncode(payload).toLowerCase();
    for (final token in _forbiddenFieldFragments) {
      if (serialized.contains('"$token') || serialized.contains('${token}_key')) {
        throw StateError('Refused to transmit forbidden key material field: $token');
      }
    }
  }

  Future<Map<String, dynamic>> submitSignedTransaction(
    SignedTransactionEnvelope envelope,
  ) async {
    final bodyMap = envelope.toJson();
    assertNoKeyMaterial(bodyMap);

    final response = await _httpClient.post(
      endpoint,
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode(bodyMap),
    );
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw StateError('Relay rejected transaction: HTTP ${response.statusCode}');
    }
    final decoded = jsonDecode(response.body) as Map<String, dynamic>;
    assertNoKeyMaterial(decoded);
    return decoded;
  }
}
