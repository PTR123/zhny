/// 设备模型
class Device {
  final int id;
  final String name;
  final String code;
  final String? description;
  final String deviceType;
  final String? deviceSn;
  final int? farmId;
  final String? location;
  final String status;
  final String mode;
  final bool isActive;
  final double? currentValue;
  final double? minValue;
  final double? maxValue;
  final String? unit;
  final DateTime? lastSeen;
  final DateTime createdAt;

  Device({
    required this.id,
    required this.name,
    required this.code,
    this.description,
    required this.deviceType,
    this.deviceSn,
    this.farmId,
    this.location,
    required this.status,
    required this.mode,
    required this.isActive,
    this.currentValue,
    this.minValue,
    this.maxValue,
    this.unit,
    this.lastSeen,
    required this.createdAt,
  });

  factory Device.fromJson(Map<String, dynamic> json) {
    return Device(
      id: json['id'],
      name: json['name'],
      code: json['code'],
      description: json['description'],
      deviceType: json['device_type'],
      deviceSn: json['device_sn'],
      farmId: json['farm_id'],
      location: json['location'],
      status: json['status'] ?? 'OFFLINE',
      mode: json['mode'] ?? 'MANUAL',
      isActive: json['is_active'] ?? false,
      currentValue: json['current_value']?.toDouble(),
      minValue: json['min_value']?.toDouble(),
      maxValue: json['max_value']?.toDouble(),
      unit: json['unit'],
      lastSeen: json['last_seen'] != null ? DateTime.parse(json['last_seen']) : null,
      createdAt: DateTime.parse(json['created_at']),
    );
  }

  bool get isOnline => status == 'ONLINE';
  bool get isManual => mode == 'MANUAL';
  bool get isAuto => mode == 'AUTO';
}
