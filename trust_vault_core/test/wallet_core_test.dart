import 'package:flutter_test/flutter_test.dart';
import 'package:trust_vault_core/trust_vault_core.dart';

void main() {
  const testMnemonic =
      'abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about';

  group('Prompt 1 — Wallet Core (trust_vault_core)', () {
    test('derives three distinct addresses for Solana, EVM, and Bitcoin from one BIP-39 seed', () async {
      final core = TrustVaultCore();
      expect(core.validateMnemonic(testMnemonic), isTrue);

      final accounts = await core.deriveAllAccounts(testMnemonic);
      expect(accounts.keys, containsAll(ChainType.values));

      final sol = accounts[ChainType.solana]!;
      final evm = accounts[ChainType.evm]!;
      final btc = accounts[ChainType.bitcoin]!;

      // All three addresses must be distinct
      final uniqueAddresses = {sol.address, evm.address, btc.address};
      expect(uniqueAddresses.length, equals(3));

      // Distinct BIP-44 paths
      expect(sol.derivationPath, equals("m/44'/501'/0'/0'"));
      expect(evm.derivationPath, equals("m/44'/60'/0'/0/0"));
      expect(btc.derivationPath, equals("m/44'/0'/0'/0/0"));
      expect({sol.derivationPath, evm.derivationPath, btc.derivationPath}.length, equals(3));

      // Address format sanity checks
      expect(evm.address.startsWith('0x'), isTrue);
      expect(evm.address.length, equals(42));
      expect(btc.address.startsWith('bc1q'), isTrue);
      expect(sol.address.length, greaterThanOrEqualTo(32));

      // No private key fields exposed in JSON or string representation
      for (final account in accounts.values) {
        final jsonKeys = account.toJson().keys.map((k) => k.toLowerCase());
        expect(jsonKeys, isNot(contains('privatekey')));
        expect(jsonKeys, isNot(contains('seed')));
        expect(account.toString().toLowerCase(), isNot(contains('private')));
      }
    });

    test('derivation is deterministic for the same seed', () async {
      final core = TrustVaultCore();
      final first = await core.deriveAllAccounts(testMnemonic);
      final second = await core.deriveAllAccounts(testMnemonic);

      for (final chain in ChainType.values) {
        expect(first[chain]!.address, equals(second[chain]!.address));
        expect(first[chain]!.publicKeyHex, equals(second[chain]!.publicKeyHex));
      }
    });
  });
}
