import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:trust_vault_core/trust_vault_core.dart';

void main() {
  testWidgets('Prompt 45 — forced null reference renders branded recovery screen without raw exception text', (tester) async {
    final logs = <LocalErrorLogEntry>[];
    var shouldThrow = true;

    await tester.pumpWidget(MaterialApp(
      home: TrustVaultErrorBoundary(
        localLogs: logs,
        builder: (context) {
          if (shouldThrow) {
            String? missingValue;
            // Force a null check error
            return Text(missingValue!);
          }
          return const Scaffold(body: Text('Recovered OK'));
        },
      ),
    ));

    expect(find.byKey(const Key('trust_vault_recovery_screen')), findsOneWidget);
    expect(find.byKey(const Key('recovery_retry_btn')), findsOneWidget);
    // Raw exception text must never be displayed to the user
    expect(find.textContaining('Null check operator'), findsNothing);
    expect(logs.length, equals(1));
    expect(logs.first.rawError, contains('Null check operator'));

    // Tap Retry after resolving error -> recovers cleanly
    shouldThrow = false;
    await tester.tap(find.byKey(const Key('recovery_retry_btn')));
    await tester.pump();
    expect(find.text('Recovered OK'), findsOneWidget);
  });
}
