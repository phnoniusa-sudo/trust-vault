import 'dart:convert';
import 'dart:typed_data';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:trust_vault_core/trust_vault_core.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('Prompt 2 — True non-custodial signing', () {
    const iosChannel = MethodChannel('com.trustvault.signer/secure_enclave');
    const androidChannel = MethodChannel('com.trustvault.signer/android_keystore');

    setUp(() {
      TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
          .setMockMethodCallHandler(iosChannel, (call) async {
        expect(call.method, equals('signDigest'));
        final args = Map<String, dynamic>.from(call.arguments as Map);
        expect(args['requireHardwareBacked'], isTrue);
        return 'se_sig_${args['digestHex']}';
      });

      TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
          .setMockMethodCallHandler(androidChannel, (call) async {
        expect(call.method, equals('signDigest'));
        final args = Map<String, dynamic>.from(call.arguments as Map);
        expect(args['requireHardwareBacked'], isTrue);
        return 'ks_sig_${args['digestHex']}';
      });
    });

    tearDown(() {
      TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
          .setMockMethodCallHandler(iosChannel, null);
      TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
          .setMockMethodCallHandler(androidChannel, null);
    });

    test('iOS Secure Enclave & Android Keystore sign on-device; server receives & returns zero private key material', () async {
      final capturedRequests = <String>[];
      final mockClient = MockClient((request) async {
        capturedRequests.add(request.body);
        final payload = jsonDecode(request.body) as Map<String, dynamic>;
        return http.Response(
          jsonEncode({
            'status': 'accepted',
            'tx_id': 'tx_${payload['chain']}_001',
            'signer_backend': payload['signer_backend'],
            'signature_verified': true,
          }),
          200,
          headers: {'content-type': 'application/json'},
        );
      });

      final relay = NonCustodialRelayClient(
        endpoint: Uri.parse('http://localhost:8000/v1/wallet/relay'),
        httpClient: mockClient,
      );

      final iosSigner = PlatformHardwareSigner(
        backend: HardwareSignerBackend.iosSecureEnclave,
      );
      final androidSigner = PlatformHardwareSigner(
        backend: HardwareSignerBackend.androidKeystore,
      );

      final unsignedBytes = Uint8List.fromList(utf8.encode('transfer:100:usdc'));

      final iosEnvelope = await iosSigner.signTransaction(
        chain: ChainType.solana,
        keyAlias: 'tv_sol_0',
        publicKeyHex: '02aabbccddeeff',
        unsignedTxBytes: unsignedBytes,
      );
      final iosResponse = await relay.submitSignedTransaction(iosEnvelope);

      final androidEnvelope = await androidSigner.signTransaction(
        chain: ChainType.evm,
        keyAlias: 'tv_evm_0',
        publicKeyHex: '03112233445566',
        unsignedTxBytes: unsignedBytes,
      );
      final androidResponse = await relay.submitSignedTransaction(androidEnvelope);

      expect(iosResponse['status'], equals('accepted'));
      expect(androidResponse['status'], equals('accepted'));
      expect(capturedRequests.length, equals(2));

      // Verify neither requests nor responses contain any private key material
      final forbidden = ['private_key', 'privatekey', 'mnemonic', 'seed', 'xprv', 'secret_key'];
      for (final body in [
        ...capturedRequests,
        jsonEncode(iosResponse),
        jsonEncode(androidResponse),
      ]) {
        final lower = body.toLowerCase();
        for (final term in forbidden) {
          expect(lower, isNot(contains(term)));
        }
      }
    });
  });
}
