import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:trust_vault_app/main.dart';

void main() {
  testWidgets('home screen shows Trust Vault and active chains from settings', (tester) async {
    SharedPreferences.setMockInitialValues(<String, Object>{
      'trust_vault_chain_settings_v1':
          '{"solana":{"allowed":true,"pqEnabled":false},"evm":{"allowed":false,"pqEnabled":false},"bitcoin":{"allowed":true,"pqEnabled":false}}',
    });
    await tester.pumpWidget(const TrustVaultApp());
    await tester.pumpAndSettle();
    expect(find.text('Trust Vault'), findsOneWidget);
    expect(find.text('solana'), findsOneWidget);
    expect(find.text('bitcoin'), findsOneWidget);
    expect(find.text('evm'), findsNothing);
    expect(find.byType(NavigationRail), findsOneWidget);
    expect(find.text('Governance'), findsOneWidget);
    expect(find.text('Purchase'), findsOneWidget);
  });
}
