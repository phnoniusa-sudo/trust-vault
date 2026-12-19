import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:trust_vault_core/trust_vault_core.dart';

void main() {
  testWidgets('Prompt 40 — primary RPC outage triggers failover to Infura secondary within 15s and renders banner', (tester) async {
    final sw = Stopwatch()..start();
    final auditEvents = <RpcFailoverEvent>[];

    final mockClient = MockClient((req) async {
      if (req.url.host.contains('alchemy')) {
        return http.Response('Service Unavailable', 503);
      }
      return http.Response('{"jsonrpc":"2.0","id":1,"result":"ok"}', 200);
    });

    final manager = RpcFallbackManager(
      httpClient: mockClient,
      onFailoverAudit: auditEvents.add,
    );

    final resp = await manager.sendRpcPost('{"jsonrpc":"2.0","id":1,"method":"getHealth"}');
    sw.stop();

    expect(resp.statusCode, equals(200));
    expect(sw.elapsed.inSeconds, lessThan(15));
    expect(manager.isFallbackActive, isTrue);
    expect(manager.activeNode.id, equals('infura_secondary'));
    expect(auditEvents.length, equals(1));
    expect(auditEvents.first.fromNodeId, equals('alchemy_primary'));
    expect(auditEvents.first.toNodeId, equals('infura_secondary'));

    await tester.pumpWidget(MaterialApp(
      home: Scaffold(body: RpcFallbackBanner(manager: manager)),
    ));
    expect(find.byKey(const Key('rpc_fallback_banner')), findsOneWidget);
    expect(find.textContaining('infura_secondary'), findsOneWidget);
  });
}
