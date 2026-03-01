import 'package:flutter_test/flutter_test.dart';
import 'package:smart_agriculture/providers/user_provider.dart';
import 'package:smart_agriculture/main.dart';

void main() {
  testWidgets('App initializes correctly', (WidgetTester tester) async {
    // Build our app and trigger a frame.
    final userProvider = UserProvider();
    await userProvider.init();
    await tester.pumpWidget(MyApp(userProvider: userProvider));

    // Verify app loads
    expect(find.text('智慧农业'), findsOneWidget);
  });
}
