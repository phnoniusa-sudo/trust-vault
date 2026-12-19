import 'package:flutter/material.dart';
import '../models/wallet_account.dart';

class MoonPaySandboxQuote {
  const MoonPaySandboxQuote({
    required this.chain,
    required this.destinationAddress,
    required this.amountUsd,
    required this.feePercent,
    required this.feeUsd,
    required this.estimatedSettlementMinutes,
    required this.sandboxCheckoutUrl,
  });

  final ChainType chain;
  final String destinationAddress;
  final double amountUsd;
  final double feePercent;
  final double feeUsd;
  final int estimatedSettlementMinutes;
  final Uri sandboxCheckoutUrl;
}

class MoonPaySandboxService {
  static double feeRateForAmount(double amountUsd) =>
      amountUsd < 1000.0 ? 1.9 : 1.0;

  static int estimatedMinutesForChain(ChainType chain) {
    switch (chain) {
      case ChainType.solana:
        return 1;
      case ChainType.evm:
        return 2;
      case ChainType.bitcoin:
        return 10; // Bitcoin SegWit ~10 minutes
    }
  }

  MoonPaySandboxQuote createSandboxQuote({
    required ChainType chain,
    required String destinationAddress,
    required double amountUsd,
  }) {
    final feePct = feeRateForAmount(amountUsd);
    final feeUsd = double.parse((amountUsd * feePct / 100.0).toStringAsFixed(2));
    final currencyCode = switch (chain) {
      ChainType.solana => 'sol',
      ChainType.evm => 'eth',
      ChainType.bitcoin => 'btc',
    };
    final url = Uri.https('buy-sandbox.moonpay.com', '/', {
      'currencyCode': currencyCode,
      'walletAddress': destinationAddress,
      'baseCurrencyAmount': amountUsd.toStringAsFixed(2),
      'sandbox': 'true',
    });
    return MoonPaySandboxQuote(
      chain: chain,
      destinationAddress: destinationAddress,
      amountUsd: amountUsd,
      feePercent: feePct,
      feeUsd: feeUsd,
      estimatedSettlementMinutes: estimatedMinutesForChain(chain),
      sandboxCheckoutUrl: url,
    );
  }
}

/// Prompt 30 — MoonPay Sandbox On-Ramp Widget (Purchase Menu ONLY, never Home Screen).
class PurchaseMenuOnRampPage extends StatefulWidget {
  const PurchaseMenuOnRampPage({
    super.key,
    required this.accounts,
    this.initialAmountUsd = 500.0,
    this.initialChain = ChainType.solana,
  });

  final Map<ChainType, WalletAccount> accounts;
  final double initialAmountUsd;
  final ChainType initialChain;

  @override
  State<PurchaseMenuOnRampPage> createState() => _PurchaseMenuOnRampPageState();
}

class _PurchaseMenuOnRampPageState extends State<PurchaseMenuOnRampPage> {
  final _service = MoonPaySandboxService();
  late ChainType _selectedChain;
  late double _amountUsd;
  String? _statusMessage;

  @override
  void initState() {
    super.initState();
    _selectedChain = widget.initialChain;
    _amountUsd = widget.initialAmountUsd;
  }

  @override
  Widget build(BuildContext context) {
    final account = widget.accounts[_selectedChain]!;
    final quote = _service.createSandboxQuote(
      chain: _selectedChain,
      destinationAddress: account.address,
      amountUsd: _amountUsd,
    );

    return Scaffold(
      appBar: AppBar(title: const Text('Purchase Menu — MoonPay Sandbox On-Ramp')),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Licensed Third-Party Vendor: MoonPay (Sandbox KYC & Card Payment)'),
            const SizedBox(height: 12),
            Text('Destination Address: ${quote.destinationAddress}'),
            Text('Fee: ${quote.feePercent.toStringAsFixed(1)}% (USD ${quote.feeUsd.toStringAsFixed(2)})'),
            Text('Estimated Settlement: ~${quote.estimatedSettlementMinutes} min'),
            const SizedBox(height: 16),
            ElevatedButton(
              key: const Key('moonpay_sandbox_confirm_btn'),
              onPressed: () {
                setState(() {
                  _statusMessage =
                      'Sandbox test card completed for ${_selectedChain.name} (~${quote.estimatedSettlementMinutes} min)';
                });
              },
              child: const Text('Confirm Sandbox Purchase'),
            ),
            if (_statusMessage != null) ...[
              const SizedBox(height: 12),
              Text(_statusMessage!, key: const Key('moonpay_status_text')),
            ],
          ],
        ),
      ),
    );
  }
}
