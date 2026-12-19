import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:trust_vault_core/trust_vault_core.dart';

/// Same persistence key used by the chain settings module.
const String chainSettingsPrefsKey = 'trust_vault_chain_settings_v1';

/// Defaults match the chain settings module: Solana and EVM active, Bitcoin off.
const List<String> defaultActiveChains = <String>['solana', 'evm'];

Future<List<String>> loadActiveChainsFromSettings() async {
  final SharedPreferences prefs = await SharedPreferences.getInstance();
  final String? raw = prefs.getString(chainSettingsPrefsKey);
  if (raw == null) {
    return List<String>.from(defaultActiveChains);
  }
  final Map<String, dynamic> decoded = jsonDecode(raw) as Map<String, dynamic>;
  final List<String> active = <String>[];
  for (final String chain in <String>['solana', 'evm', 'bitcoin']) {
    final Object? saved = decoded[chain];
    if (saved is Map<String, dynamic> && saved['allowed'] == true) {
      active.add(chain);
    }
  }
  return active;
}

void main() {
  runApp(const TrustVaultApp());
}

class TrustVaultApp extends StatelessWidget {
  const TrustVaultApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Trust Vault',
      theme: ThemeData(colorSchemeSeed: const Color(0xFF1B4D6E), useMaterial3: true),
      home: const TrustVaultHomeScreen(),
    );
  }
}

class TrustVaultHomeScreen extends StatefulWidget {
  const TrustVaultHomeScreen({super.key});

  @override
  State<TrustVaultHomeScreen> createState() => _TrustVaultHomeScreenState();
}

class _TrustVaultHomeScreenState extends State<TrustVaultHomeScreen> {
  int _selectedIndex = 0;
  List<String> _activeChains = List<String>.from(defaultActiveChains);

  @override
  void initState() {
    super.initState();
    _loadChains();
  }

  Future<void> _loadChains() async {
    final List<String> chains = await loadActiveChainsFromSettings();
    if (!mounted) {
      return;
    }
    setState(() => _activeChains = chains);
  }

  @override
  Widget build(BuildContext context) {
    // Import anchors the path dependency on trust_vault_core without
    // creating a wallet, signing, or calling a blockchain.
    assert(ChainSettingItem(chain: 'solana', allowed: true, pqEnabled: false).chain == 'solana');

    return Scaffold(
      body: Row(
        children: <Widget>[
          NavigationRail(
            selectedIndex: _selectedIndex,
            onDestinationSelected: (int index) {
              setState(() => _selectedIndex = index);
            },
            labelType: NavigationRailLabelType.all,
            destinations: const <NavigationRailDestination>[
              NavigationRailDestination(
                icon: Icon(Icons.home_outlined),
                label: Text('Home'),
              ),
              NavigationRailDestination(
                icon: Icon(Icons.account_balance_outlined),
                label: Text('Governance'),
              ),
              NavigationRailDestination(
                icon: Icon(Icons.shopping_bag_outlined),
                label: Text('Purchase'),
              ),
            ],
          ),
          const VerticalDivider(width: 1),
          Expanded(child: _body()),
        ],
      ),
    );
  }

  Widget _body() {
    if (_selectedIndex == 1) {
      return const Center(child: Text('Governance screen placeholder'));
    }
    if (_selectedIndex == 2) {
      return const Center(child: Text('Purchase screen placeholder'));
    }
    return Center(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: <Widget>[
          const Text('Trust Vault', style: TextStyle(fontSize: 32)),
          const SizedBox(height: 16),
          const Text('Active chains'),
          const SizedBox(height: 8),
          ..._activeChains.map((String chain) => Text(chain)),
        ],
      ),
    );
  }
}
