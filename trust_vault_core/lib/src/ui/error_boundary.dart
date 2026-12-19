import 'package:flutter/material.dart';

enum TrustVaultErrorKind {
  networkTimeout,
  invalidSeed,
  policyRejection,
  rpcOutage,
  unexpected,
}

class LocalErrorLogEntry {
  const LocalErrorLogEntry({
    required this.kind,
    required this.rawError,
    required this.stackTrace,
    required this.deviceInfo,
    required this.timestampUtc,
  });

  final TrustVaultErrorKind kind;
  final String rawError;
  final String stackTrace;
  final String deviceInfo;
  final String timestampUtc;
}

class TrustVaultErrorMapper {
  static TrustVaultErrorKind classify(Object error) {
    final msg = error.toString().toLowerCase();
    if (msg.contains('timeout')) return TrustVaultErrorKind.networkTimeout;
    if (msg.contains('mnemonic') || msg.contains('seed')) return TrustVaultErrorKind.invalidSeed;
    if (msg.contains('policy') || msg.contains('403')) return TrustVaultErrorKind.policyRejection;
    if (msg.contains('rpc')) return TrustVaultErrorKind.rpcOutage;
    return TrustVaultErrorKind.unexpected;
  }

  static String userFriendlyMessage(TrustVaultErrorKind kind) {
    switch (kind) {
      case TrustVaultErrorKind.networkTimeout:
        return 'The connection timed out. Please check your network and retry.';
      case TrustVaultErrorKind.invalidSeed:
        return 'The recovery phrase is invalid. Please verify all words and try again.';
      case TrustVaultErrorKind.policyRejection:
        return 'This transaction was blocked by your active wallet governance policy.';
      case TrustVaultErrorKind.rpcOutage:
        return 'Blockchain nodes are temporarily unreachable. Switching to fallback.';
      case TrustVaultErrorKind.unexpected:
        return 'Trust Vault encountered an unexpected issue. Your keys remain safe on-device.';
    }
  }
}

/// Prompt 45 — Global Error Boundary & Branded Recovery Screen (never exposes raw exceptions).
class TrustVaultErrorBoundary extends StatefulWidget {
  const TrustVaultErrorBoundary({
    super.key,
    required this.builder,
    this.deviceInfo = 'trust-vault-client',
    this.localLogs,
  });

  final Widget Function(BuildContext context) builder;
  final String deviceInfo;
  final List<LocalErrorLogEntry>? localLogs;

  @override
  State<TrustVaultErrorBoundary> createState() => _TrustVaultErrorBoundaryState();
}

class _TrustVaultErrorBoundaryState extends State<TrustVaultErrorBoundary> {
  TrustVaultErrorKind? _caughtKind;

  void _recordError(Object error, StackTrace stack) {
    final kind = TrustVaultErrorMapper.classify(error);
    widget.localLogs?.add(
      LocalErrorLogEntry(
        kind: kind,
        rawError: error.toString(),
        stackTrace: stack.toString(),
        deviceInfo: widget.deviceInfo,
        timestampUtc: DateTime.now().toUtc().toIso8601String(),
      ),
    );
    _caughtKind = kind;
  }

  @override
  Widget build(BuildContext context) {
    if (_caughtKind != null) {
      return _buildRecoveryScreen(_caughtKind!);
    }
    try {
      return widget.builder(context);
    } catch (err, st) {
      _recordError(err, st);
      return _buildRecoveryScreen(_caughtKind!);
    }
  }

  Widget _buildRecoveryScreen(TrustVaultErrorKind kind) {
    return Scaffold(
      key: const Key('trust_vault_recovery_screen'),
      appBar: AppBar(title: const Text('Trust Vault Recovery')),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(Icons.shield_outlined, size: 48),
              const SizedBox(height: 12),
              Text(
                TrustVaultErrorMapper.userFriendlyMessage(kind),
                key: const Key('recovery_friendly_message'),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 16),
              ElevatedButton(
                key: const Key('recovery_retry_btn'),
                onPressed: () => setState(() => _caughtKind = null),
                child: const Text('Retry'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
