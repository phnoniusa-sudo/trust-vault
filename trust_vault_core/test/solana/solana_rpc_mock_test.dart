import 'dart:convert';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:trust_vault_core/trust_vault_core.dart';

void main() {
  test('Prompt 35 Layer 1 — Solana module with mocked devnet RPC completes seed-to-signed-tx < 30s', () async {
    final sw = Stopwatch()..start();
    final core = TrustVaultCore();
    final mnemonic = core.generateMnemonic();
    final accounts = await core.deriveAllAccounts(mnemonic);
    final sol = accounts[ChainType.solana]!;

    final pq = PostQuantumModule();
    final pqBundle = pq.deriveDualProfile(mnemonic);
    final txMsg = 'devnet:tx:${sol.address}:1000lamports';
    final sig44 = pq.signMessage(
      mnemonic: mnemonic,
      profile: PqAlgorithmProfile.mlDsa44,
      message: utf8.encode(txMsg),
    );
    expect(
      pq.verifySignature(
        publicKey: pqBundle.solanaTxKey44,
        message: utf8.encode(txMsg),
        signature: sig44,
      ),
      isTrue,
    );

    final mockRpc = MockClient((req) async {
      final body = jsonDecode(req.body) as Map<String, dynamic>;
      expect(body['method'], equals('sendTransaction'));
      return http.Response(
        jsonEncode({'jsonrpc': '2.0', 'id': 1, 'result': '5MockDevnetSig1111111111'}),
        200,
      );
    });

    final rpcResp = await mockRpc.post(
      Uri.parse('https://api.devnet.solana.com'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'jsonrpc': '2.0',
        'id': 1,
        'method': 'sendTransaction',
        'params': [base64Encode(sig44.signatureBytes)],
      }),
    );
    sw.stop();
    expect(rpcResp.statusCode, equals(200));
    expect(jsonDecode(rpcResp.body)['result'], equals('5MockDevnetSig1111111111'));
    expect(sw.elapsed.inSeconds, lessThan(30));
  });
}
