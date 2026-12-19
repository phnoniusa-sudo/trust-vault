import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:trust_vault_core/trust_vault_core.dart';

void main() {
  const mnemonic =
      'abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about';

  group('Prompt 30 — MoonPay Sandbox On-Ramp (Purchase Menu Only)', () {
    test('fee tiers: 1.9% under USD 1000, 1.0% at/above USD 1000; Bitcoin SegWit ~10 min', () async {
      final accounts = await TrustVaultCore().deriveAllAccounts(mnemonic);
      final svc = MoonPaySandboxService();

      final qSol = svc.createSandboxQuote(
        chain: ChainType.solana,
        destinationAddress: accounts[ChainType.solana]!.address,
        amountUsd: 500.0,
      );
      expect(qSol.feePercent, equals(1.9));
      expect(qSol.sandboxCheckoutUrl.host, equals('buy-sandbox.moonpay.com'));

      final qEth = svc.createSandboxQuote(
        chain: ChainType.evm,
        destinationAddress: accounts[ChainType.evm]!.address,
        amountUsd: 1500.0,
      );
      expect(qEth.feePercent, equals(1.0));

      final qBtc = svc.createSandboxQuote(
        chain: ChainType.bitcoin,
        destinationAddress: accounts[ChainType.bitcoin]!.address,
        amountUsd: 250.0,
      );
      expect(qBtc.destinationAddress.startsWith('bc1q'), isTrue);
      expect(qBtc.estimatedSettlementMinutes, equals(10));
    });

    testWidgets('displays user own wallet address and fee before sandbox confirmation', (tester) async {
      final accounts = await TrustVaultCore().deriveAllAccounts(mnemonic);
      await tester.pumpWidget(MaterialApp(
        home: PurchaseMenuOnRampPage(
          accounts: accounts,
          initialAmountUsd: 500.0,
          initialChain: ChainType.solana,
        ),
      ));

      expect(find.textContaining(accounts[ChainType.solana]!.address), findsOneWidget);
      expect(find.textContaining('1.9%'), findsOneWidget);

      await tester.tap(find.byKey(const Key('moonpay_sandbox_confirm_btn')));
      await tester.pump();
      expect(find.textContaining('Sandbox test card completed for solana'), findsOneWidget);
    });
  });
}
