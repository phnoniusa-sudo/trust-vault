import 'dart:math';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

/// Hardware-backed encrypted seed storage channel (Secure Enclave / Android Keystore).
/// Never writes plaintext recovery phrases to SharedPreferences.
class HardwareSeedVault {
  HardwareSeedVault({MethodChannel? channel})
      : _channel = channel ?? const MethodChannel('com.trustvault.signer/secure_storage');

  final MethodChannel _channel;

  Future<void> storeEncryptedSeed(String mnemonic) async {
    await _channel.invokeMethod<void>('storeEncryptedSeed', {
      'payload': mnemonic,
      'hardwareBacked': true,
    });
  }
}

/// Prompt 38 — BIP-39 Seed Backup Screen + 3-Word Verification Challenge.
class SeedRecoveryFlowPage extends StatefulWidget {
  const SeedRecoveryFlowPage({
    super.key,
    required this.mnemonic,
    required this.onWalletUnlocked,
    this.challengeIndices,
    this.seedVault,
  });

  final String mnemonic;
  final VoidCallback onWalletUnlocked;
  final List<int>? challengeIndices;
  final HardwareSeedVault? seedVault;

  @override
  State<SeedRecoveryFlowPage> createState() => _SeedRecoveryFlowPageState();
}

class _SeedRecoveryFlowPageState extends State<SeedRecoveryFlowPage> {
  late final List<String> _words;
  late final List<int> _challengeIndices;
  bool _confirmedWrittenDown = false;
  bool _inChallengeStep = false;
  String? _errorText;
  final List<TextEditingController> _controllers =
      List.generate(3, (_) => TextEditingController());

  @override
  void initState() {
    super.initState();
    _words = widget.mnemonic.trim().split(RegExp(r'\s+'));
    if (widget.challengeIndices != null && widget.challengeIndices!.length == 3) {
      _challengeIndices = widget.challengeIndices!;
    } else {
      final rng = Random.secure();
      final picked = <int>{};
      while (picked.length < 3) {
        picked.add(rng.nextInt(_words.length));
      }
      _challengeIndices = picked.toList()..sort();
    }
  }

  @override
  void dispose() {
    for (final c in _controllers) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _submitChallenge() async {
    for (var i = 0; i < 3; i++) {
      final expected = _words[_challengeIndices[i]];
      final entered = _controllers[i].text.trim().toLowerCase();
      if (entered != expected.toLowerCase()) {
        setState(() {
          _errorText = 'Incorrect word order or value. Please verify your recovery phrase.';
        });
        return;
      }
    }
    if (widget.seedVault != null) {
      await widget.seedVault!.storeEncryptedSeed(widget.mnemonic);
    }
    setState(() => _errorText = null);
    widget.onWalletUnlocked();
  }

  @override
  Widget build(BuildContext context) {
    if (_inChallengeStep) {
      return Scaffold(
        appBar: AppBar(title: const Text('Verify Recovery Phrase')),
        body: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            children: [
              for (var i = 0; i < 3; i++)
                TextField(
                  key: Key('challenge_word_$i'),
                  controller: _controllers[i],
                  decoration: InputDecoration(
                    labelText: 'Word #${_challengeIndices[i] + 1}',
                  ),
                ),
              if (_errorText != null) ...[
                const SizedBox(height: 8),
                Text(_errorText!, key: const Key('challenge_error'), style: const TextStyle(color: Colors.red)),
              ],
              const SizedBox(height: 16),
              ElevatedButton(
                key: const Key('verify_challenge_btn'),
                onPressed: _submitChallenge,
                child: const Text('Verify & Unlock Wallet'),
              ),
            ],
          ),
        ),
      );
    }

    return Scaffold(
      appBar: AppBar(title: const Text('Backup Recovery Phrase')),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Expanded(
              child: GridView.builder(
                gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                  crossAxisCount: 3,
                  childAspectRatio: 3,
                ),
                itemCount: _words.length,
                itemBuilder: (_, idx) => Card(
                  child: Center(child: Text('${idx + 1}. ${_words[idx]}')),
                ),
              ),
            ),
            CheckboxListTile(
              key: const Key('written_down_checkbox'),
              title: const Text('I have written these down'),
              value: _confirmedWrittenDown,
              onChanged: (v) => setState(() => _confirmedWrittenDown = v == true),
            ),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                TextButton(
                  key: const Key('copy_phrase_btn'),
                  onPressed: _confirmedWrittenDown
                      ? () => Clipboard.setData(ClipboardData(text: widget.mnemonic))
                      : null,
                  child: const Text('Copy Phrase'),
                ),
                ElevatedButton(
                  key: const Key('proceed_to_challenge_btn'),
                  onPressed: _confirmedWrittenDown
                      ? () => setState(() => _inChallengeStep = true)
                      : null,
                  child: const Text('Continue'),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
