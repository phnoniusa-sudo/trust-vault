import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

class RpcNodeEndpoint {
  const RpcNodeEndpoint({required this.id, required this.url});

  final String id;
  final Uri url;
}

class RpcFailoverEvent {
  const RpcFailoverEvent({
    required this.fromNodeId,
    required this.toNodeId,
    required this.timestampUtc,
    required this.reason,
  });

  final String fromNodeId;
  final String toNodeId;
  final String timestampUtc;
  final String reason;
}

/// Prompt 40 — Ordered RPC node rotation layer (Alchemy -> Infura -> Public Solana Devnet).
class RpcFallbackManager {
  RpcFallbackManager({
    List<RpcNodeEndpoint>? endpoints,
    required http.Client httpClient,
    this.failureThreshold = 3,
    this.onFailoverAudit,
  })  : _endpoints = endpoints ??
            [
              RpcNodeEndpoint(id: 'alchemy_primary', url: Uri.parse('https://solana-devnet.g.alchemy.com/v2/ENV_KEY')),
              RpcNodeEndpoint(id: 'infura_secondary', url: Uri.parse('https://solana-devnet.infura.io/v3/ENV_KEY')),
              RpcNodeEndpoint(id: 'solana_public_devnet', url: Uri.parse('https://api.devnet.solana.com')),
            ],
        _client = httpClient;

  final List<RpcNodeEndpoint> _endpoints;
  final http.Client _client;
  final int failureThreshold;
  final void Function(RpcFailoverEvent event)? onFailoverAudit;

  int _activeIndex = 0;
  int _consecutiveFailures = 0;
  final List<RpcFailoverEvent> failoverLog = [];

  RpcNodeEndpoint get activeNode => _endpoints[_activeIndex];
  bool get isFallbackActive => _activeIndex > 0;

  Future<http.Response> sendRpcPost(String jsonBody) async {
    var attempts = 0;
    final maxAttempts = _endpoints.length * failureThreshold;

    while (attempts < maxAttempts) {
      attempts++;
      final node = activeNode;
      try {
        final resp = await _client.post(
          node.url,
          headers: {'Content-Type': 'application/json'},
          body: jsonBody,
        );
        if (resp.statusCode >= 200 && resp.statusCode < 300) {
          _consecutiveFailures = 0;
          return resp;
        }
        _recordFailure('HTTP ${resp.statusCode}');
      } catch (e) {
        _recordFailure(e.runtimeType.toString());
      }
    }
    throw StateError('All RPC nodes exhausted.');
  }

  void _recordFailure(String reason) {
    _consecutiveFailures++;
    if (_consecutiveFailures >= failureThreshold && _activeIndex < _endpoints.length - 1) {
      final prev = _endpoints[_activeIndex];
      _activeIndex++;
      _consecutiveFailures = 0;
      final next = _endpoints[_activeIndex];
      final event = RpcFailoverEvent(
        fromNodeId: prev.id,
        toNodeId: next.id,
        timestampUtc: DateTime.now().toUtc().toIso8601String(),
        reason: reason,
      );
      failoverLog.add(event);
      onFailoverAudit?.call(event);
    }
  }
}

/// Non-blocking Flutter banner shown when RPC fallback node is active.
class RpcFallbackBanner extends StatelessWidget {
  const RpcFallbackBanner({super.key, required this.manager});

  final RpcFallbackManager manager;

  @override
  Widget build(BuildContext context) {
    if (!manager.isFallbackActive) return const SizedBox.shrink();
    return MaterialBanner(
      key: const Key('rpc_fallback_banner'),
      content: Text('RPC fallback active: connected via ${manager.activeNode.id}'),
      actions: const [SizedBox.shrink()],
    );
  }
}
