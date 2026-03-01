/// 传感器数据模型
class SensorData {
  final int id;
  final int deviceId;
  final String deviceName;
  final double? temperature;
  final double? humidity;
  final double? soilMoisture;
  final double? light;
  final double? co2;
  final DateTime recordedAt;

  SensorData({
    required this.id,
    required this.deviceId,
    required this.deviceName,
    this.temperature,
    this.humidity,
    this.soilMoisture,
    this.light,
    this.co2,
    required this.recordedAt,
  });

  factory SensorData.fromJson(Map<String, dynamic> json) {
    return SensorData(
      id: json['id'],
      deviceId: json['device_id'],
      deviceName: json['device_name'] ?? '',
      temperature: json['temperature']?.toDouble(),
      humidity: json['humidity']?.toDouble(),
      soilMoisture: json['soil_moisture']?.toDouble(),
      light: json['light']?.toDouble(),
      co2: json['co2']?.toDouble(),
      recordedAt: DateTime.parse(json['recorded_at']),
    );
  }
}

/// 传感器实时数据
class RealtimeSensorData {
  final int deviceId;
  final String deviceName;
  final String deviceType;
  final int farmId;
  final String farmName;
  final double? temperature;
  final double? humidity;
  final double? soilMoisture;
  final double? soilPh;
  final double? light;
  final double? co2;
  final double? windSpeed;
  final double? rainfall;
  final DateTime? recordedAt;
  final String deviceStatus;

  RealtimeSensorData({
    required this.deviceId,
    required this.deviceName,
    required this.deviceType,
    required this.farmId,
    required this.farmName,
    this.temperature,
    this.humidity,
    this.soilMoisture,
    this.soilPh,
    this.light,
    this.co2,
    this.windSpeed,
    this.rainfall,
    this.recordedAt,
    required this.deviceStatus,
  });

  factory RealtimeSensorData.fromJson(Map<String, dynamic> json) {
    return RealtimeSensorData(
      deviceId: json['device_id'],
      deviceName: json['device_name'] ?? '',
      deviceType: json['device_type'] ?? '',
      farmId: json['farm_id'],
      farmName: json['farm_name'] ?? '',
      temperature: json['temperature']?.toDouble(),
      humidity: json['humidity']?.toDouble(),
      soilMoisture: json['soil_moisture']?.toDouble(),
      soilPh: json['soil_ph']?.toDouble(),
      light: json['light_intensity']?.toDouble(),
      co2: json['co2']?.toDouble(),
      windSpeed: json['wind_speed']?.toDouble(),
      rainfall: json['rainfall']?.toDouble(),
      recordedAt: json['recorded_at'] != null ? DateTime.parse(json['recorded_at']) : null,
      deviceStatus: json['device_status'] ?? 'unknown',
    );
  }
}
