import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:trust_vault_core/trust_vault_core.dart';

void main() {
  testWidgets('Prompt 42 — rapid-fire taps cap at 10/min, show countdown, and log throttle locally', (tester) async {
    var networkCalls = 0;
    final fixedNow = DateTime.utc(2026, 12, 19, 12, 0, 0);
    final limiter = ClientRateLimiter(maxTokensPerMinute: 10, clock: () => fixedNow);

    await tester.pumpWidget(MaterialApp(
      home: Scaffold(
        body: ThrottledActionWidget(
          endpoint: '/v1/wallet/policy',
          limiter: limiter,
          onNetworkCall: () => networkCalls++,
        ),
      ),
    ));

    // Tap 15 times rapidly -> only 10 reach network, 5 throttled locally
    for (var i = 0; i < 15; i++) {
      await tester.tap(find.byKey(const Key('throttled_action_btn')));
      await tester.pump();
    }

    expect(networkCalls, equals(10));
    expect(limiter.localThrottleLog.length, equals(5));
    expect(find.byKey(const Key('throttle_countdown_text')), findsOneWidget);
    expect(find.textContaining('Retry in'), findsOneWidget);
  });
}
