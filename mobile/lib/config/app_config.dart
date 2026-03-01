/// 应用配置
class AppConfig {
  // API 基础地址 - 请根据实际情况修改为你的设备IP
  // 示例：http://192.168.1.100:8000/api/v1
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8000/api/v1', // Android 模拟器默认
  );

  // iOS 模拟器使用 localhost
  static const String baseUrlIOS = 'http://localhost:8000/api/v1';

  // 应用名称
  static const String appName = '智慧农业';

  // Token 存储键
  static const String tokenKey = 'access_token';
  static const String refreshTokenKey = 'refresh_token';
  static const String userKey = 'user_data';
}
