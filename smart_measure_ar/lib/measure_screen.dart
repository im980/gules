import 'package:flutter/material.dart';
import 'package:permission_handler/permission_handler.dart';
import 'package:ar_flutter_plugin/ar_flutter_plugin.dart';
import 'package:ar_flutter_plugin/datatypes/node_types.dart';
import 'package:ar_flutter_plugin/managers/ar_session_manager.dart';
import 'package:ar_flutter_plugin/managers/ar_object_manager.dart';
import 'package:ar_flutter_plugin/managers/ar_anchor_manager.dart';
import 'package:ar_flutter_plugin/models/ar_anchor.dart';
import 'package:ar_flutter_plugin/models/ar_node.dart';
import 'package:ar_flutter_plugin/models/ar_hittest_result.dart';
import 'package:flutter/services.dart';
import 'package:vector_math/vector_math_64.dart';
import 'dart.math';
import 'database_helper.dart';

/// The main screen of the application where AR measurement takes place.
class MeasureScreen extends StatefulWidget {
  const MeasureScreen({super.key});

  @override
  State<MeasureScreen> createState() => _MeasureScreenState();
}

class _MeasureScreenState extends State<MeasureScreen> {
  late ARSessionManager arSessionManager;
  late ARObjectManager arObjectManager;
  late ARAnchorManager arAnchorManager;

  // State variables for UI and logic
  String _hintText = "Press 'Start' to begin.";
  String _measurementText = "";
  bool _isReadyToMeasure = false;

  // Lists to keep track of AR objects
  final List<ARNode> _nodes = [];
  final List<ARAnchor> _anchors = [];

  // Database helper instance
  final dbHelper = DatabaseHelper();

  @override
  void dispose() {
    super.dispose();
    arSessionManager.dispose();
  }

  /// Requests camera permission from the user.
  Future<void> _requestCameraPermission() async {
    final status = await Permission.camera.request();
    setState(() {
      if (status.isGranted) {
        _isReadyToMeasure = true;
        _hintText = "Move phone slowly to find a surface.";
      } else {
        _hintText = "Camera permission is required to measure.";
      }
    });
  }

  /// Callback executed when the AR view is created.
  void _onARViewCreated(
      ARSessionManager sessionManager, ARObjectManager objectManager,
      ARAnchorManager anchorManager, ARLocationManager locationManager) {
    arSessionManager = sessionManager;
    arObjectManager = objectManager;
    arAnchorManager = anchorManager;

    // Initialize the AR session
    arSessionManager.onInitialize(
      showFeaturePoints: true, // Shows detected feature points
      showPlanes: true,        // Renders detected planes
      showWorldOrigin: false,  // Hides the world origin axis
      handleTaps: true,        // Enables tap handling
    );
    arObjectManager.onInitialize();

    // Set the callback for when a plane or point is tapped
    arSessionManager.onPlaneOrPointTap = _onPlaneOrPointTapped;
  }

  /// Handles tap events on detected AR planes.
  Future<void> _onPlaneOrPointTapped(List<ARHitTestResult> hitTestResults) async {
    // Select the first hit result on a plane
    final singleHitTestResult = hitTestResults.firstWhere(
        (hitTestResult) => hitTestResult.type == ARHitTestResultType.plane);

    // Create a new anchor at the tapped location
    final newAnchor = ARPlaneAnchor(transformation: singleHitTestResult.worldTransform);
    final didAddAnchor = await arAnchorManager.addAnchor(newAnchor);

    if (didAddAnchor == true) {
      _anchors.add(newAnchor);

      // Add a visual node (a small sphere) at the anchor's position
      final newNode = ARNode(
        type: NodeType.sphere,
        materials: [
          Material(
            color: Colors.lightBlueAccent,
            shading: Shading.unshaded,
          )
        ],
        scale: Vector3(0.03, 0.03, 0.03), // Small sphere
      );

      final didAddNode = await arObjectManager.addNode(newNode, planeAnchor: newAnchor);
      if (didAddNode == true) {
        _nodes.add(newNode);
        // Update hint text based on the number of points
        setState(() {
           if (_nodes.length == 1) {
            _hintText = "Tap on a second point to measure.";
          }
        });
        // Calculate the distance if we have at least two points
        _calculateDistance();
      }
    }
  }

  /// Calculates the distance between the last two added anchors.
  void _calculateDistance() {
    if (_anchors.length < 2) {
      return;
    }

    // Get the transformation matrices of the last two anchors
    final transform1 = _anchors[_anchors.length - 2].transformation;
    final transform2 = _anchors.last.transformation;

    // Calculate the distance between their world positions
    final distance = _getDistanceBetweenMatrices(transform1, transform2);

    // Update the UI with the calculated distance in centimeters
    setState(() {
      _measurementText = "${(distance * 100).toStringAsFixed(2)} cm";
      _hintText = "Tap again to continue or Save.";
    });
  }

  /// Helper function to compute the Euclidean distance between two 4x4 transformation matrices.
  double _getDistanceBetweenMatrices(Matrix4 matrix1, Matrix4 matrix2) {
    final translation1 = matrix1.getTranslation();
    final translation2 = matrix2.getTranslation();
    return translation1.distanceTo(translation2);
  }

  /// Removes the last added anchor and node.
  void _onRemovePointPressed() {
    if (_nodes.isNotEmpty && _anchors.isNotEmpty) {
      arObjectManager.removeNode(_nodes.last);
      arAnchorManager.removeAnchor(_anchors.last);
      _nodes.removeLast();
      _anchors.removeLast();

      // Recalculate distance if enough points remain, otherwise clear the text
      if (_anchors.length >= 2) {
        _calculateDistance();
      } else {
        setState(() {
          _measurementText = "";
           _hintText = _nodes.isEmpty ? "Tap to place a starting point." : "Tap a second point to measure.";
        });
      }
    }
  }

  /// Saves the current measurement to the local database.
  Future<void> _onSaveMeasurementPressed() async {
    if (_measurementText.isNotEmpty) {
      final measurement = Measurement(
        value: _measurementText,
        timestamp: DateTime.now().toIso8601String(),
      );
      await dbHelper.insertMeasurement(measurement);

      // Show a confirmation message
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("Measurement Saved!")),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("Smart Measure AR"),
        backgroundColor: Theme.of(context).colorScheme.inversePrimary,
      ),
      body: Stack(
        children: [
          // Main AR View or initial message
          _isReadyToMeasure
              ? ARView(onARViewCreated: _onARViewCreated)
              : Center(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      const Icon(Icons.camera_alt, size: 100, color: Colors.grey),
                      const SizedBox(height: 20),
                      Text(_hintText, style: const TextStyle(fontSize: 18, color: Colors.black54)),
                    ],
                  ),
                ),

           // Crosshair in the center of the screen to help with aiming
           if (_isReadyToMeasure)
            const Center(
              child: Icon(Icons.add, color: Colors.white, size: 30),
            ),

          // Top overlay for hints and measurement display
          Positioned(
            top: 20,
            left: 0,
            right: 0,
            child: Center(
              child: Container(
                padding: const EdgeInsets.symmetric(horizontal: 16.0, vertical: 8.0),
                decoration: BoxDecoration(
                  color: Colors.black.withOpacity(0.6),
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Column(
                  children: [
                    Text(
                      _hintText,
                      style: const TextStyle(color: Colors.white, fontSize: 16),
                    ),
                    if (_measurementText.isNotEmpty)
                      Padding(
                        padding: const EdgeInsets.only(top: 8.0),
                        child: Text(
                          _measurementText,
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 28,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ),
                  ],
                ),
              ),
            ),
          ),

          // Bottom overlay for control buttons
          Positioned(
            bottom: 30,
            left: 0,
            right: 0,
            child: _isReadyToMeasure
                ? Row(
                    mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                    children: [
                      // Button to undo the last point
                      FloatingActionButton(
                        onPressed: _onRemovePointPressed,
                        heroTag: 'remove_point',
                        child: const Icon(Icons.undo),
                      ),
                      // Button to save the current measurement
                      FloatingActionButton(
                        onPressed: _onSaveMeasurementPressed,
                        heroTag: 'save',
                        child: const Icon(Icons.save),
                      ),
                    ],
                  )
                : ElevatedButton.icon(
                    onPressed: _requestCameraPermission,
                    icon: const Icon(Icons.camera),
                    label: const Text("Start Measuring"),
                  ),
          ),
        ],
      ),
    );
  }
}
