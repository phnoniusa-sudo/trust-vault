/// Public-only wallet account metadata.
/// Private keys never leave the device and are intentionally absent from this model.
enum ChainType { solana, evm, bitcoin }

class WalletAccount {
  const WalletAccount({
    required this.chain,
    required this.address,
    required this.publicKeyHex,
    required this.derivationPath,
  });

  final ChainType chain;
  final String address;
  final String publicKeyHex;
  final String derivationPath;

  Map<String, dynamic> toJson() => {
        'chain': chain.name,
        'address': address,
        'publicKeyHex': publicKeyHex,
        'derivationPath': derivationPath,
      };

  @override
  String toString() =>
      'WalletAccount(chain: ${chain.name}, address: $address, derivationPath: $derivationPath)';
}
