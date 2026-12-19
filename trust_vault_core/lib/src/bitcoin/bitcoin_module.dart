import 'dart:typed_data';
import 'package:bip32/bip32.dart' as bip32;
import 'package:bip39/bip39.dart' as bip39;
import 'package:crypto/crypto.dart' as dart_crypto;
import 'package:pointycastle/digests/ripemd160.dart';
import '../models/wallet_account.dart';

/// Bitcoin derivation module generating native SegWit (Bech32 P2WPKH, bc1q...) addresses
/// from a BIP-39 seed using BIP-44 path m/44'/0'/0'/0/<index>.
class BitcoinWalletModule {
  static const String defaultPath = "m/44'/0'/0'/0/0";
  static const String _bech32Charset = 'qpzry9x8gf2tvdw0s3jn54khce6mua7l';

  WalletAccount deriveFromMnemonic(
    String mnemonic, {
    int addressIndex = 0,
    String hrp = 'bc',
  }) {
    final path = "m/44'/0'/0'/0/$addressIndex";
    final seed = bip39.mnemonicToSeed(mnemonic);
    try {
      final root = bip32.BIP32.fromSeed(seed);
      final child = root.derivePath(path);
      final compressedPubKey = Uint8List.fromList(child.publicKey);
      final sha256Hash = dart_crypto.sha256.convert(compressedPubKey).bytes;
      final ripemd = RIPEMD160Digest();
      final pubKeyHash = ripemd.process(Uint8List.fromList(sha256Hash));
      final address = _encodeSegwitAddress(hrp, 0, pubKeyHash);
      final pubHex = compressedPubKey
          .map((b) => b.toRadixString(16).padLeft(2, '0'))
          .join();
      return WalletAccount(
        chain: ChainType.bitcoin,
        address: address,
        publicKeyHex: pubHex,
        derivationPath: path,
      );
    } finally {
      seed.fillRange(0, seed.length, 0);
    }
  }

  static String _encodeSegwitAddress(String hrp, int version, Uint8List program) {
    final data = <int>[version, ..._convertBits(program, 8, 5, true)];
    final checksum = _createChecksum(hrp, data);
    final combined = [...data, ...checksum];
    final encoded = combined.map((d) => _bech32Charset[d]).join();
    return '${hrp}1$encoded';
  }

  static List<int> _convertBits(Uint8List data, int fromBits, int toBits, bool pad) {
    var acc = 0;
    var bits = 0;
    final ret = <int>[];
    final maxv = (1 << toBits) - 1;
    for (final value in data) {
      acc = (acc << fromBits) | value;
      bits += fromBits;
      while (bits >= toBits) {
        bits -= toBits;
        ret.add((acc >> bits) & maxv);
      }
    }
    if (pad && bits > 0) {
      ret.add((acc << (toBits - bits)) & maxv);
    }
    return ret;
  }

  static int _polymod(List<int> values) {
    const gen = [0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3];
    var chk = 1;
    for (final v in values) {
      final b = chk >> 25;
      chk = ((chk & 0x1ffffff) << 5) ^ v;
      for (var i = 0; i < 5; i++) {
        if (((b >> i) & 1) != 0) {
          chk ^= gen[i];
        }
      }
    }
    return chk;
  }

  static List<int> _hrpExpand(String hrp) {
    final ret = <int>[];
    for (final c in hrp.codeUnits) {
      ret.add(c >> 5);
    }
    ret.add(0);
    for (final c in hrp.codeUnits) {
      ret.add(c & 31);
    }
    return ret;
  }

  static List<int> _createChecksum(String hrp, List<int> data) {
    final values = [..._hrpExpand(hrp), ...data, 0, 0, 0, 0, 0, 0];
    final mod = _polymod(values) ^ 1;
    return List<int>.generate(6, (i) => (mod >> (5 * (5 - i))) & 31);
  }
}
