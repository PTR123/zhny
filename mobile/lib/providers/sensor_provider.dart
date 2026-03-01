import 'dart:async';
import 'package:flutter/foundation.dart';
import '../models/sensor_data.dart';
import '../services/api_service.dart';

class SensorProvider extends ChangeNotifier {
  final ApiService _api = ApiService();

  List<RealtimeSensorData> _realtimeData = [];
  List<SensorData> _historyData = [];
  bool _isLoading = false;
  String? _error;
  Timer? _refreshTimer;

  List<RealtimeSensorData> get realtimeData => _realtimeData;
  List<SensorData> get historyData => _historyData;
  bool get isLoading => _isLoading;
  String? get error => _error;

  /// 获取实时数据
  Future<void> fetchRealtimeData({int? farmId}) async {
    try {
      _realtimeData = await _api.getRealtimeSensorData(farmId: farmId);
      notifyListeners();
    } catch (e) {
      _error = '获取实时数据失败';
      notifyListeners();
    }
  }

  /// 获取历史数据
  Future<void> fetchHistoryData({
    int? deviceId,
    DateTime? startTime,
    DateTime? endTime,
  }) async {
    _isLoading = true;
    notifyListeners();

    try {
      _historyData = await _api.getSensorHistory(
        deviceId: deviceId,
        startTime: startTime,
        endTime: endTime,
      );
      _isLoading = false;
      notifyListeners();
    } catch (e) {
      _error = '获取历史数据失败';
      _isLoading = false;
      notifyListeners();
    }
  }

  /// 开始自动刷新实时数据
  void startAutoRefresh({int? farmId, int intervalSeconds = 30}) {
    _refreshTimer?.cancel();
    fetchRealtimeData(farmId: farmId);
    _refreshTimer = Timer.periodic(Duration(seconds: intervalSeconds), (_) {
      fetchRealtimeData(farmId: farmId);
    });
  }

  /// 停止自动刷新
  void stopAutoRefresh() {
    _refreshTimer?.cancel();
    _refreshTimer = null;
  }

  @override
  void dispose() {
    stopAutoRefresh();
    super.dispose();
  }
}
