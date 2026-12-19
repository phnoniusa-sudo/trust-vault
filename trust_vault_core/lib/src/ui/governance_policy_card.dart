import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

class ChainPolicyCardItem {
  const ChainPolicyCardItem({
    required this.chain,
    required this.allowed,
    required this.pqStatus,
    required this.coveragePct,
  });

  final String chain;
  final bool allowed;
  final String pqStatus;
  final double coveragePct;
}

/// Prompt 9 — Drag-and-drop Governance Chain Policy Card.
/// Displays active chains, PQ status per chain, and MITRE coverage percentage.
/// Reordering persists across sessions via SharedPreferences and refreshes PolicyEngine.
class GovernanceChainPolicyCard extends StatefulWidget {
  const GovernanceChainPolicyCard({
    super.key,
    required this.policyEngineBaseUrl,
    http.Client? httpClient,
    this.onPolicyEngineRefreshed,
  }) : _httpClient = httpClient;

  final String policyEngineBaseUrl;
  final http.Client? _httpClient;
  final VoidCallback? onPolicyEngineRefreshed;

  @override
  State<GovernanceChainPolicyCard> createState() =>
      _GovernanceChainPolicyCardState();
}

class _GovernanceChainPolicyCardState extends State<GovernanceChainPolicyCard> {
  static const _orderPrefsKey = 'trust_vault_governance_card_order_v1';
  late final http.Client _client;
  List<ChainPolicyCardItem> _items = const [
    ChainPolicyCardItem(chain: 'solana', allowed: true, pqStatus: 'ML-DSA-44', coveragePct: 94.0),
    ChainPolicyCardItem(chain: 'evm', allowed: true, pqStatus: 'Classical', coveragePct: 88.0),
    ChainPolicyCardItem(chain: 'bitcoin', allowed: false, pqStatus: 'Classical', coveragePct: 76.0),
  ];

  @override
  void initState() {
    super.initState();
    _client = widget._httpClient ?? http.Client();
    _loadSavedOrder();
  }

  Future<void> _loadSavedOrder() async {
    final prefs = await SharedPreferences.getInstance();
    final savedOrder = prefs.getStringList(_orderPrefsKey);
    if (savedOrder != null && savedOrder.isNotEmpty) {
      final byName = {for (final item in _items) item.chain: item};
      final reordered = <ChainPolicyCardItem>[];
      for (final name in savedOrder) {
        final found = byName.remove(name);
        if (found != null) reordered.add(found);
      }
      reordered.addAll(byName.values);
      if (mounted) {
        setState(() => _items = reordered);
      }
    }
  }

  Future<void> reorder(int oldIndex, int newIndex) async {
    final list = List<ChainPolicyCardItem>.from(_items);
    if (newIndex > oldIndex) newIndex -= 1;
    final moved = list.removeAt(oldIndex);
    list.insert(newIndex, moved);
    setState(() => _items = list);

    final prefs = await SharedPreferences.getInstance();
    await prefs.setStringList(_orderPrefsKey, list.map((e) => e.chain).toList());

    // Trigger PolicyEngine refresh
    final refreshUri = Uri.parse('${widget.policyEngineBaseUrl}/v1/wallet/policy/chains');
    await _client.get(refreshUri);
    widget.onPolicyEngineRefreshed?.call();
  }

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: const EdgeInsets.all(12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Padding(
            padding: EdgeInsets.all(12),
            child: Text(
              'Governance Chain Policy',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
          ),
          SizedBox(
            height: 240,
            child: ReorderableListView.builder(
              key: const Key('governance_policy_reorder_list'),
              itemCount: _items.length,
              onReorder: reorder,
              itemBuilder: (context, index) {
                final item = _items[index];
                return ListTile(
                  key: Key('policy_card_${item.chain}'),
                  leading: Icon(
                    item.allowed ? Icons.check_circle : Icons.block,
                    color: item.allowed ? Colors.green : Colors.red,
                  ),
                  title: Text(item.chain.toUpperCase()),
                  subtitle: Text(
                    'PQ: ${item.pqStatus} | MITRE Coverage: ${item.coveragePct.toStringAsFixed(1)}%',
                  ),
                  trailing: const Icon(Icons.drag_handle),
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}
