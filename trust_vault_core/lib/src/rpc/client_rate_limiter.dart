import 'package:flutter/material.dart';

class ThrottleLogEntry {
  const ThrottleLogEntry({
    required this.endpoint,
    required this.timestampUtc,
    required this.retryAfterSeconds,
  });

  final String endpoint;
  final String timestampUtc;
  final int retryAfterSeconds;
}

/// Prompt 42 — Token-bucket client-side rate limiter (10 req/min/endpoint).
/// Logs throttle events strictly locally; never transmits them to the server.
class ClientRateLimiter {
  ClientRateLimiter({
    this.maxTokensPerMinute = 10,
    DateTime Function()? clock,
  }) : _clock = clock ?? DateTime.now;

  final int maxTokensPerMinute;
  final DateTime Function() _clock;
  final Map<String, List<DateTime>> _buckets = {};
  final List<ThrottleLogEntry> localThrottleLog = [];

  int retryAfterSeconds(String endpoint) {
    final now = _clock();
    final windowStart = now.subtract(const Duration(minutes: 1));
    final history = _buckets.putIfAbsent(endpoint, () => <DateTime>[]);
    history.removeWhere((t) => t.isBefore(windowStart));
    if (history.length < maxTokensPerMinute) return 0;
    final oldest = history.first;
    final wait = oldest.add(const Duration(minutes: 1)).difference(now).inSeconds;
    return wait < 1 ? 1 : wait;
  }

  bool tryAcquire(String endpoint) {
    final wait = retryAfterSeconds(endpoint);
    if (wait > 0) {
      localThrottleLog.add(
        ThrottleLogEntry(
          endpoint: endpoint,
          timestampUtc: _clock().toUtc().toIso8601String(),
          retryAfterSeconds: wait,
        ),
      );
      return false;
    }
    _buckets[endpoint]!.add(_clock());
    return true;
  }
}

/// Demo throttled button widget surfacing visible countdown when rate limit is reached.
class ThrottledActionWidget extends StatefulWidget {
  const ThrottledActionWidget({
    super.key,
    required this.endpoint,
    required this.limiter,
    required this.onNetworkCall,
  });

  final String endpoint;
  final ClientRateLimiter limiter;
  final VoidCallback onNetworkCall;

  @override
  State<ThrottledActionWidget> createState() => _ThrottledActionWidgetState();
}

class _ThrottledActionWidgetState extends State<ThrottledActionWidget> {
  String? _throttleBanner;

  void _handleTap() {
    if (widget.limiter.tryAcquire(widget.endpoint)) {
      setState(() => _throttleBanner = null);
      widget.onNetworkCall();
    } else {
      final wait = widget.limiter.retryAfterSeconds(widget.endpoint);
      setState(() => _throttleBanner = 'Rate limit reached. Retry in ${wait}s.');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        ElevatedButton(
          key: const Key('throttled_action_btn'),
          onPressed: _handleTap,
          child: const Text('Submit Policy Check'),
        ),
        if (_throttleBanner != null)
          Text(_throttleBanner!, key: const Key('throttle_countdown_text')),
      ],
    );
  }
}
