import 'dart:typed_data';
import 'package:bip32/bip32.dart' as bip32;
import 'package:bip39/bip39.dart' as bip39;
import 'package:web3dart/web3dart.dart';
import '../models/wallet_account.dart';

/// EVM derivation module using web3dart + BIP-32/BIP-39.
/// Derives keys on BIP-44 path m/44'/60'/0'/0/<index> and zeroes private key buffers immediately.
class EvmWalletModule {
  static const String defaultPath = "m/44'/60'/0'/0/0";

  WalletAccount deriveFromMnemonic(
    String mnemonic, {
    int addressIndex = 0,
  }) {
    final path = "m/44'/60'/0'/0/$addressIndex";
    final seed = bip39.mnemonicToSeed(mnemonic);
    final root = bip32.BIP32.fromSeed(seed);
    final child = root.derivePath(path);
    final privBytes = Uint8List.fromList(child.privateKey!);
    try {
      final credentials = EthPrivateKey(privBytes);
      final address = credentials.address.hexEip55;
      final pubHex = child.publicKey
          .map((b) => b.toRadixString(16).padLeft(2, '0'))
          .join();
      return WalletAccount(
        chain: ChainType.evm,
        address: address,
        publicKeyHex: pubHex,
        derivationPath: path,
      );
    } finally {
      privBytes.fillRange(0, privBytes.length, 0);
      seed.fillRange(0, seed.length, 0);
    }
  }
}
