import 'package:flutter/material.dart';
import 'measure_screen.dart';

// The entry point of the application.
void main() {
  runApp(const SmartMeasureAR());
}

/// The root widget of the Smart Measure AR application.
class SmartMeasureAR extends StatelessWidget {
  const SmartMeasureAR({super.key});

  @override
  Widget build(BuildContext context) {
    // MaterialApp is the root of the app's widget tree.
    return MaterialApp(
      title: 'Smart Measure AR',
      // Defines the overall theme of the application using Material Design 3.
      theme: ThemeData(
        // Generates a color scheme from a seed color.
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.deepPurple),
        useMaterial3: true,
      ),
      // The home screen of the application.
      home: const MeasureScreen(),
    );
  }
}
