import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

class ChainSettingItem {
  ChainSettingItem({
    required this.chain,
    required this.allowed,
    required this.pqEnabled,
  });

  final String chain;
  bool allowed;
  bool pqEnabled;
}

/// Prompt 8 — Flutter Chain Settings UI with SharedPreferences persistence,
/// Post-Quantum confirmation dialog, and PolicyEngine /v1/wallet/policy/chains sync.
class ChainSettingsPage extends StatefulWidget {
  const ChainSettingsPage({
    super.key,
    required this.policyEngineBaseUrl,
    http.Client? httpClient,
    this.onAuditRecord,
  }) : _httpClient = httpClient;

  final String policyEngineBaseUrl;
  final http.Client? _httpClient;
  final void Function(Map<String, dynamic> auditRecord)? onAuditRecord;

  @override
  State<ChainSettingsPage> createState() => _ChainSettingsPageState();
}

class _ChainSettingsPageState extends State<ChainSettingsPage> {
  static const _prefsKey = 'trust_vault_chain_settings_v1';
  late final http.Client _client;
  bool _loading = true;
  final List<ChainSettingItem> _chains = [
    ChainSettingItem(chain: 'solana', allowed: true, pqEnabled: false),
    ChainSettingItem(chain: 'evm', allowed: true, pqEnabled: false),
    ChainSettingItem(chain: 'bitcoin', allowed: false, pqEnabled: false),
  ];

  @override
  void initState() {
    super.initState();
    _client = widget._httpClient ?? http.Client();
    _loadPrefs();
  }

  Future<void> _loadPrefs() async {
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getString(_prefsKey);
    if (raw != null) {
      final decoded = jsonDecode(raw) as Map<String, dynamic>;
      for (final item in _chains) {
        final saved = decoded[item.chain] as Map<String, dynamic>?;
        if (saved != null) {
          item.allowed = saved['allowed'] == true;
          item.pqEnabled = saved['pqEnabled'] == true;
        }
      }
    }
    if (mounted) {
      setState(() => _loading = false);
    }
  }

  Future<void> _savePrefs() async {
    final prefs = await SharedPreferences.getInstance();
    final payload = {
      for (final c in _chains)
        c.chain: {'allowed': c.allowed, 'pqEnabled': c.pqEnabled},
    };
    await prefs.setString(_prefsKey, jsonEncode(payload));
  }

  Future<void> _syncServerPolicy(ChainSettingItem item) async {
    final uri = Uri.parse('${widget.policyEngineBaseUrl}/v1/wallet/policy/chains');
    final resp = await _client.put(
      uri,
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'chain': item.chain,
        'allowed': item.allowed,
        'require_pq_signature': item.pqEnabled,
      }),
    );
    if (resp.statusCode >= 200 && resp.statusCode < 300) {
      final body = jsonDecode(resp.body) as Map<String, dynamic>;
      final audit = body['audit_record'] as Map<String, dynamic>?;
      if (audit != null && widget.onAuditRecord != null) {
        widget.onAuditRecord!(audit);
      }
    }
  }

  Future<void> _toggleChain(ChainSettingItem item, bool value) async {
    setState(() => item.allowed = value);
    await _savePrefs();
    await _syncServerPolicy(item);
  }

  Future<void> _togglePq(ChainSettingItem item, bool value) async {
    if (value) {
      final confirmed = await showDialog<bool>(
        context: context,
        builder: (ctx) => AlertDialog(
          title: const Text('Enable Post-Quantum Mode'),
          content: Text(
            'Require NIST FIPS 204 ML-DSA signatures for ${item.chain.toUpperCase()} transactions?',
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(ctx).pop(false),
              child: const Text('Cancel'),
            ),
            ElevatedButton(
              key: const Key('confirm_pq_button'),
              onPressed: () => Navigator.of(ctx).pop(true),
              child: const Text('Enable PQ'),
            ),
          ],
        ),
      );
      if (confirmed != true) return;
    }
    setState(() => item.pqEnabled = value);
    await _savePrefs();
    await _syncServerPolicy(item);
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }
    return Scaffold(
      appBar: AppBar(title: const Text('Chain Policy Settings')),
      body: ListView(
        children: _chains.map((item) {
          return Card(
            margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
            child: Column(
              children: [
                SwitchListTile(
                  key: Key('toggle_${item.chain}'),
                  title: Text(item.chain.toUpperCase()),
                  subtitle: Text(item.allowed ? 'Policy: ALLOW' : 'Policy: BLOCK'),
                  value: item.allowed,
                  onChanged: (v) => _toggleChain(item, v),
                ),
                SwitchListTile(
                  key: Key('pq_${item.chain}'),
                  title: const Text('Post-Quantum Mode (ML-DSA)'),
                  value: item.pqEnabled,
                  onChanged: (v) => _togglePq(item, v),
                ),
              ],
            ),
          );
        }).toList(),
      ),
    );
  }
}
