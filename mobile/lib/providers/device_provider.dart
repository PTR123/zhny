import 'package:flutter/foundation.dart';
import '../models/device.dart';
import '../services/api_service.dart';

class DeviceProvider extends ChangeNotifier {
  final ApiService _api = ApiService();

  List<Device> _devices = [];
  bool _isLoading = false;
  String? _error;

  List<Device> get devices => _devices;
  bool get isLoading => _isLoading;
  String? get error => _error;

  /// 获取设备列表
  Future<void> fetchDevices({int? farmId}) async {
    _isLoading = true;
    notifyListeners();

    try {
      _devices = await _api.getDevices(farmId: farmId);
      _isLoading = false;
      notifyListeners();
    } catch (e) {
      _error = '获取设备列表失败';
      _isLoading = false;
      notifyListeners();
    }
  }

  /// 控制设备
  Future<bool> controlDevice(int id, {required String action, double? value}) async {
    try {
      final device = await _api.controlDevice(id, action: action, value: value);
      final index = _devices.indexWhere((d) => d.id == id);
      if (index != -1) {
        _devices[index] = device;
        notifyListeners();
      }
      return true;
    } catch (e) {
      _error = '控制设备失败';
      notifyListeners();
      return false;
    }
  }

  /// 设置设备模式
  Future<bool> setDeviceMode(int id, String mode) async {
    try {
      final device = await _api.setDeviceMode(id, mode);
      final index = _devices.indexWhere((d) => d.id == id);
      if (index != -1) {
        _devices[index] = device;
        notifyListeners();
      }
      return true;
    } catch (e) {
      _error = '设置模式失败';
      notifyListeners();
      return false;
    }
  }

  /// 根据 ID 获取设备
  Device? getDeviceById(int id) {
    return _devices.firstWhere((d) => d.id == id);
  }

  /// 获取在线设备
  List<Device> get onlineDevices => _devices.where((d) => d.isOnline).toList();
}
