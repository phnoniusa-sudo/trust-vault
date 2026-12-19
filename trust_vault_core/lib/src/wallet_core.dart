import 'package:bip39/bip39.dart' as bip39;
import 'bitcoin/bitcoin_module.dart';
import 'evm/evm_module.dart';
import 'solana/solana_module.dart';
import 'models/wallet_account.dart';

/// Multi-chain non-custodial wallet core.
/// Derives Solana, EVM, and Bitcoin accounts from a single BIP-39 recovery phrase
/// using distinct BIP-44 paths while keeping all private keys strictly on-device.
class TrustVaultCore {
  TrustVaultCore({
    SolanaWalletModule? solana,
    EvmWalletModule? evm,
    BitcoinWalletModule? bitcoin,
  })  : _solana = solana ?? SolanaWalletModule(),
        _evm = evm ?? EvmWalletModule(),
        _bitcoin = bitcoin ?? BitcoinWalletModule();

  final SolanaWalletModule _solana;
  final EvmWalletModule _evm;
  final BitcoinWalletModule _bitcoin;

  String generateMnemonic({int strength = 128}) =>
      bip39.generateMnemonic(strength: strength);

  bool validateMnemonic(String mnemonic) => bip39.validateMnemonic(mnemonic);

  Future<Map<ChainType, WalletAccount>> deriveAllAccounts(String mnemonic) async {
    if (!validateMnemonic(mnemonic)) {
      throw ArgumentError('Invalid BIP-39 mnemonic phrase.');
    }
    final solAccount = await _solana.deriveFromMnemonic(mnemonic);
    final evmAccount = _evm.deriveFromMnemonic(mnemonic);
    final btcAccount = _bitcoin.deriveFromMnemonic(mnemonic);
    return {
      ChainType.solana: solAccount,
      ChainType.evm: evmAccount,
      ChainType.bitcoin: btcAccount,
    };
  }
}
