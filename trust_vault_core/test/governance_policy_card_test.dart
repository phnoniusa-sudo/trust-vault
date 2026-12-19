import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:trust_vault_core/trust_vault_core.dart';

void main() {
  group('Prompt 9 — Governance Chain Policy Card', () {
    setUp(() {
      SharedPreferences.setMockInitialValues({});
    });

    testWidgets('reordering cards persists across sessions and triggers PolicyEngine refresh', (tester) async {
      var refreshCount = 0;
      final mockClient = MockClient((request) async {
        if (request.url.path == '/v1/wallet/policy/chains' && request.method == 'GET') {
          refreshCount++;
          return http.Response(jsonEncode({'chains': []}), 200);
        }
        return http.Response('not found', 404);
      });

      await tester.pumpWidget(MaterialApp(
        home: Scaffold(
          body: GovernanceChainPolicyCard(
            policyEngineBaseUrl: 'http://localhost:8000',
            httpClient: mockClient,
          ),
        ),
      ));
      await tester.pumpAndSettle();

      // Verify initial content shows PQ status and MITRE coverage
      expect(find.textContaining('ML-DSA-44'), findsOneWidget);
      expect(find.textContaining('94.0%'), findsOneWidget);

      // Invoke ReorderableListView.onReorder moving index 2 (bitcoin) to index 0
      final list = tester.widget<ReorderableListView>(
        find.byKey(const Key('governance_policy_reorder_list')),
      );
      list.onReorder!(2, 0);
      await tester.pumpAndSettle();

      expect(refreshCount, equals(1));

      // Rebuild fresh session and verify order persisted with BITCOIN first
      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pumpAndSettle();
      await tester.pumpWidget(MaterialApp(
        home: Scaffold(
          body: GovernanceChainPolicyCard(
            policyEngineBaseUrl: 'http://localhost:8000',
            httpClient: mockClient,
          ),
        ),
      ));
      await tester.pumpAndSettle();

      final tiles = tester.widgetList<ListTile>(find.byType(ListTile)).toList();
      expect((tiles.first.title as Text).data, equals('BITCOIN'));
    });
  });
}
