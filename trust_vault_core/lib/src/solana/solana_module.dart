import 'package:solana/solana.dart';
import '../models/wallet_account.dart';

/// Solana derivation module using the official solana Dart package.
/// Derives keys on BIP-44 path m/44'/501'/<account>'/<change>' and exposes only public data.
class SolanaWalletModule {
  static const String defaultPath = "m/44'/501'/0'/0'";

  Future<WalletAccount> deriveFromMnemonic(
    String mnemonic, {
    int account = 0,
    int change = 0,
  }) async {
    final keyPair = await Ed25519HDKeyPair.fromMnemonic(
      mnemonic,
      account: account,
      change: change,
    );
    final pubBytes = keyPair.publicKey.bytes;
    final pubHex = pubBytes.map((b) => b.toRadixString(16).padLeft(2, '0')).join();
    return WalletAccount(
      chain: ChainType.solana,
      address: keyPair.address,
      publicKeyHex: pubHex,
      derivationPath: "m/44'/501'/$account'/$change'",
    );
  }
}
