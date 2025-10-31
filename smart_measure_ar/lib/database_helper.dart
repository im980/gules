import 'package:sqflite/sqflite.dart';
import 'package:path/path.dart';

/// A data model class for a single measurement record.
class Measurement {
  final int? id;         // Unique identifier for the measurement
  final String value;      // The measured value (e.g., "15.23 cm")
  final String timestamp;  // The time the measurement was saved

  Measurement({this.id, required this.value, required this.timestamp});

  /// Converts a Measurement object into a Map.
  /// The keys must correspond to the names of the columns in the database.
  Map<String, dynamic> toMap() {
    return {
      'id': id,
      'value': value,
      'timestamp': timestamp,
    };
  }
}

/// A singleton class to manage the application's database.
class DatabaseHelper {
  // Singleton instance
  static final DatabaseHelper _instance = DatabaseHelper._internal();
  factory DatabaseHelper() => _instance;
  DatabaseHelper._internal();

  static Database? _database;

  /// Returns the database instance, initializing it if necessary.
  Future<Database> get database async {
    if (_database != null) return _database!;
    _database = await _initDatabase();
    return _database!;
  }

  /// Initializes the database.
  /// This function is called if the database does not exist.
  Future<Database> _initDatabase() async {
    // Get the directory path for both Android and iOS to store the database.
    final dbPath = await getDatabasesPath();
    // Joins the path with the database file name.
    final path = join(dbPath, 'measurements.db');

    // Opens the database and creates it if it doesn't exist.
    return await openDatabase(
      path,
      version: 1,
      // The `onCreate` function is called only the first time the database is created.
      onCreate: (db, version) {
        return db.execute(
          'CREATE TABLE measurements(id INTEGER PRIMARY KEY, value TEXT, timestamp TEXT)',
        );
      },
    );
  }

  /// Inserts a new measurement into the database.
  Future<void> insertMeasurement(Measurement measurement) async {
    final db = await database;
    await db.insert(
      'measurements',
      measurement.toMap(),
      // In case of conflict (e.g., same id), replace the old data.
      conflictAlgorithm: ConflictAlgorithm.replace,
    );
  }

  /// Retrieves all measurements from the database.
  Future<List<Measurement>> getMeasurements() async {
    final db = await database;
    // Query the table for all the measurements.
    final List<Map<String, dynamic>> maps = await db.query('measurements');

    // Convert the List<Map<String, dynamic>> into a List<Measurement>.
    return List.generate(maps.length, (i) {
      return Measurement(
        id: maps[i]['id'],
        value: maps[i]['value'],
        timestamp: maps[i]['timestamp'],
      );
    });
  }
}
