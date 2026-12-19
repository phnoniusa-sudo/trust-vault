import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:trust_vault_core/trust_vault_core.dart';

void main() {
  group('Prompt 8 — Chain Settings UI', () {
    setUp(() {
      SharedPreferences.setMockInitialValues({});
    });

    testWidgets('toggling chain persists across restart, updates PolicyEngine, writes audit record, and confirms PQ', (tester) async {
      final serverUpdates = <Map<String, dynamic>>[];
      final receivedAudits = <Map<String, dynamic>>[];

      final mockClient = MockClient((request) async {
        expect(request.url.path, equals('/v1/wallet/policy/chains'));
        expect(request.method, equals('PUT'));
        final body = jsonDecode(request.body) as Map<String, dynamic>;
        serverUpdates.add(body);
        return http.Response(
          jsonEncode({
            'chain': body['chain'],
            'policy': body,
            'audit_record': {
              'event_type': 'chain_policy_updated',
              'chain': body['chain'],
              'allowed': body['allowed'],
              'audit_chain_hash_sha3': 'abc123sha3',
            },
          }),
          200,
          headers: {'content-type': 'application/json'},
        );
      });

      await tester.pumpWidget(MaterialApp(
        home: ChainSettingsPage(
          policyEngineBaseUrl: 'http://localhost:8000',
          httpClient: mockClient,
          onAuditRecord: receivedAudits.add,
        ),
      ));
      await tester.pumpAndSettle();

      // Toggle bitcoin ON
      await tester.tap(find.byKey(const Key('toggle_bitcoin')));
      await tester.pumpAndSettle();

      expect(serverUpdates.length, equals(1));
      expect(serverUpdates.first['chain'], equals('bitcoin'));
      expect(serverUpdates.first['allowed'], isTrue);
      expect(receivedAudits.length, equals(1));
      expect(receivedAudits.first['event_type'], equals('chain_policy_updated'));

      // Toggle PQ on solana -> confirmation dialog must appear
      await tester.tap(find.byKey(const Key('pq_solana')));
      await tester.pumpAndSettle();
      expect(find.text('Enable Post-Quantum Mode'), findsOneWidget);

      await tester.tap(find.byKey(const Key('confirm_pq_button')));
      await tester.pumpAndSettle();
      expect(serverUpdates.length, equals(2));
      expect(serverUpdates.last['require_pq_signature'], isTrue);

      // Simulate app restart by rebuilding a fresh ChainSettingsPage
      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pumpAndSettle();
      await tester.pumpWidget(MaterialApp(
        home: ChainSettingsPage(
          policyEngineBaseUrl: 'http://localhost:8000',
          httpClient: mockClient,
        ),
      ));
      await tester.pumpAndSettle();

      final btcTile = tester.widget<SwitchListTile>(find.byKey(const Key('toggle_bitcoin')));
      final solPqTile = tester.widget<SwitchListTile>(find.byKey(const Key('pq_solana')));
      expect(btcTile.value, isTrue);
      expect(solPqTile.value, isTrue);
    });
  });
}
