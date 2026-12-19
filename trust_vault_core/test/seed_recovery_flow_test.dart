import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:trust_vault_core/trust_vault_core.dart';

void main() {
  const mnemonic =
      'abandon ability able about above absent absorb abstract absurd abuse access accident';

  testWidgets('Prompt 38 — skipping confirmation blocks access; wrong word order rejected; right order unlocks', (tester) async {
    var unlocked = false;
    await tester.pumpWidget(MaterialApp(
      home: SeedRecoveryFlowPage(
        mnemonic: mnemonic,
        challengeIndices: const [0, 3, 11], // abandon, about, accident
        onWalletUnlocked: () => unlocked = true,
      ),
    ));

    // Continue button must be disabled before confirmation checkbox is checked
    final continueBtn = tester.widget<ElevatedButton>(
      find.byKey(const Key('proceed_to_challenge_btn')),
    );
    expect(continueBtn.onPressed, isNull);

    // Check confirmation and proceed to 3-word challenge
    await tester.tap(find.byKey(const Key('written_down_checkbox')));
    await tester.pump();
    await tester.tap(find.byKey(const Key('proceed_to_challenge_btn')));
    await tester.pumpAndSettle();

    // Enter wrong word order -> rejected
    await tester.enterText(find.byKey(const Key('challenge_word_0')), 'accident');
    await tester.enterText(find.byKey(const Key('challenge_word_1')), 'about');
    await tester.enterText(find.byKey(const Key('challenge_word_2')), 'abandon');
    await tester.tap(find.byKey(const Key('verify_challenge_btn')));
    await tester.pump();
    expect(find.byKey(const Key('challenge_error')), findsOneWidget);
    expect(unlocked, isFalse);

    // Enter correct word order -> unlocks wallet
    await tester.enterText(find.byKey(const Key('challenge_word_0')), 'abandon');
    await tester.enterText(find.byKey(const Key('challenge_word_1')), 'about');
    await tester.enterText(find.byKey(const Key('challenge_word_2')), 'accident');
    await tester.tap(find.byKey(const Key('verify_challenge_btn')));
    await tester.pump();
    expect(unlocked, isTrue);
  });
}
