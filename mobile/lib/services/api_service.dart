import 'package:dio/dio.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../config/app_config.dart';
import '../models/user.dart';
import '../models/sensor_data.dart';
import '../models/device.dart';

class ApiService {
  static final ApiService _instance = ApiService._internal();
  factory ApiService() => _instance;

  late Dio _dio;
  String? _token;

  // Token getter
  String? get token => _token;

  ApiService._internal() {
    _dio = Dio(BaseOptions(
      baseUrl: AppConfig.baseUrl,
      connectTimeout: const Duration(seconds: 10),
      receiveTimeout: const Duration(seconds: 10),
      headers: {
        'Content-Type': 'application/json',
      },
    ));

    _dio.interceptors.add(InterceptorsWrapper(
      onRequest: (options, handler) {
        if (_token != null) {
          options.headers['Authorization'] = 'Bearer $_token';
        }
        return handler.next(options);
      },
      onError: (error, handler) {
        if (error.response?.statusCode == 401) {
          // Token 过期，需要重新登录
          _token = null;
        }
        return handler.next(error);
      },
    ));
  }

  /// 初始化，从本地存储加载 token
  Future<void> init() async {
    final prefs = await SharedPreferences.getInstance();
    _token = prefs.getString(AppConfig.tokenKey);
  }

  /// 设置 token
  Future<void> setToken(String token) async {
    _token = token;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(AppConfig.tokenKey, token);
  }

  /// 清除 token
  Future<void> clearToken() async {
    _token = null;
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(AppConfig.tokenKey);
    await prefs.remove(AppConfig.refreshTokenKey);
    await prefs.remove(AppConfig.userKey);
  }

  /// 登录
  Future<AuthResponse> login(String username, String password) async {
    final response = await _dio.post('/auth/login', data: {
      'username': username,
      'password': password,
    });
    final authResponse = AuthResponse.fromJson(response.data);
    await setToken(authResponse.accessToken);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(AppConfig.refreshTokenKey, authResponse.refreshToken);
    return authResponse;
  }

  /// 注册
  Future<User> register({
    required String username,
    required String email,
    required String password,
  }) async {
    final response = await _dio.post('/auth/register', data: {
      'username': username,
      'email': email,
      'password': password,
    });
    return User.fromJson(response.data);
  }

  /// 获取当前用户信息
  Future<User> getCurrentUser() async {
    final response = await _dio.get('/auth/me');
    return User.fromJson(response.data);
  }

  /// 获取实时传感器数据
  Future<List<RealtimeSensorData>> getRealtimeSensorData({int? farmId}) async {
    final response = await _dio.get('/sensor-data/realtime',
        queryParameters: farmId != null ? {'farm_id': farmId} : null);
    return (response.data as List)
        .map((json) => RealtimeSensorData.fromJson(json))
        .toList();
  }

  /// 获取传感器历史数据
  Future<List<SensorData>> getSensorHistory({
    int? deviceId,
    DateTime? startTime,
    DateTime? endTime,
    int limit = 100,
  }) async {
    final response = await _dio.get('/sensors/history', queryParameters: {
      if (deviceId != null) 'device_id': deviceId,
      if (startTime != null) 'start_time': startTime.toIso8601String(),
      if (endTime != null) 'end_time': endTime.toIso8601String(),
      'limit': limit,
    });
    return (response.data as List)
        .map((json) => SensorData.fromJson(json))
        .toList();
  }

  /// 获取设备列表
  Future<List<Device>> getDevices({int? farmId}) async {
    final response = await _dio.get('/devices', queryParameters: {
      if (farmId != null) 'farm_id': farmId,
    });
    return (response.data as List)
        .map((json) => Device.fromJson(json))
        .toList();
  }

  /// 获取单个设备
  Future<Device> getDevice(int id) async {
    final response = await _dio.get('/devices/$id');
    return Device.fromJson(response.data);
  }

  /// 控制设备
  Future<Device> controlDevice(int id, {
    required String action,
    double? value,
  }) async {
    final response = await _dio.post('/devices/$id/control', data: {
      'action': action,
      if (value != null) 'value': value,
    });
    return Device.fromJson(response.data);
  }

  /// 设置设备模式
  Future<Device> setDeviceMode(int id, String mode) async {
    final response = await _dio.put('/devices/$id/mode', data: {'mode': mode});
    return Device.fromJson(response.data);
  }
}
