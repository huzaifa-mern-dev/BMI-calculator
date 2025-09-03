#!/usr/bin/env python3
"""
Advanced BMI Calculator (CLI)
- Supports Metric (kg, m/cm) and Imperial (lb, ft+in/in)
- BMI tracking with history
- Age and gender considerations
- Ideal weight calculations
- Body fat percentage estimation
- Health recommendations
- Data persistence (JSON-like format)
Usage:
  python bmi_calculator.py
"""
import json
import os
from typing import Tuple, List, Dict, Optional
from datetime import datetime

class BMICalculator:
    def __init__(self):
        self.data_file = "bmi_history.json"
        self.history = self._load_history()
    
    def calculate_bmi(self, weight: float, height: float, system: str = "metric") -> float:
        """Calculate BMI with enhanced validation."""
        if weight <= 0 or height <= 0:
            raise ValueError("Weight and height must be positive numbers.")
        if system.lower() == "metric":
            bmi = weight / (height ** 2)
        elif system.lower() == "imperial":
            bmi = (weight / (height ** 2)) * 703
        else:
            raise ValueError("System must be 'metric' or 'imperial'.")
        return bmi

    def bmi_category(self, bmi: float) -> str:
        """Classify BMI per WHO adult categories."""
        if bmi < 16:
            return "Severely underweight"
        elif bmi < 18.5:
            return "Underweight"
        elif 18.5 <= bmi < 25:
            return "Normal weight"
        elif 25 <= bmi < 30:
            return "Overweight"
        elif 30 <= bmi < 35:
            return "Obesity class I"
        elif 35 <= bmi < 40:
            return "Obesity class II"
        else:
            return "Obesity class III"

    def calculate_ideal_weight(self, height: float, gender: str, system: str = "metric") -> Dict[str, float]:
        """Calculate ideal weight using multiple formulas."""
        if system == "imperial":
            height_cm = height * 2.54
        else:
            height_cm = height * 100
        
        # Robinson Formula
        if gender.lower() == "male":
            robinson = 52 + 1.9 * max(0, (height_cm - 152.4) / 2.54)
        else:
            robinson = 49 + 1.7 * max(0, (height_cm - 152.4) / 2.54)
        
        # Miller Formula
        if gender.lower() == "male":
            miller = 56.2 + 1.41 * max(0, (height_cm - 152.4) / 2.54)
        else:
            miller = 53.1 + 1.36 * max(0, (height_cm - 152.4) / 2.54)
        
        # BMI-based ideal weight (BMI 22)
        if system == "metric":
            bmi_ideal = 22 * (height ** 2)
        else:
            bmi_ideal = 22 * ((height * 2.54 / 100) ** 2)
        
        if system == "imperial":
            robinson *= 2.205
            miller *= 2.205
            bmi_ideal *= 2.205
        
        return {
            "robinson": robinson,
            "miller": miller,
            "bmi_based": bmi_ideal,
            "average": (robinson + miller + bmi_ideal) / 3
        }

    def estimate_body_fat(self, bmi: float, age: int, gender: str) -> float:
        """Estimate body fat percentage using BMI, age, and gender."""
        if gender.lower() == "male":
            body_fat = (1.20 * bmi) + (0.23 * age) - 16.2
        else:
            body_fat = (1.20 * bmi) + (0.23 * age) - 5.4
        return max(0, body_fat)

    def get_health_recommendations(self, bmi: float, category: str, age: int) -> List[str]:
        """Provide health recommendations based on BMI and age."""
        recommendations = []
        
        if category == "Severely underweight":
            recommendations.extend([
                "Consult a healthcare provider immediately",
                "Consider nutritional counseling",
                "Focus on healthy weight gain strategies"
            ])
        elif category == "Underweight":
            recommendations.extend([
                "Increase caloric intake with nutrient-dense foods",
                "Include healthy fats and proteins in diet",
                "Consider strength training exercises"
            ])
        elif category == "Normal weight":
            recommendations.extend([
                "Maintain current weight with balanced diet",
                "Regular physical activity (150 min/week)",
                "Monitor weight changes periodically"
            ])
        elif category == "Overweight":
            recommendations.extend([
                "Aim for gradual weight loss (1-2 lbs/week)",
                "Increase physical activity and reduce caloric intake",
                "Focus on portion control and healthy foods"
            ])
        else:  # Obesity classes
            recommendations.extend([
                "Consult healthcare provider for weight management plan",
                "Consider supervised diet and exercise program",
                "Monitor for obesity-related health conditions"
            ])
        
        if age > 65:
            recommendations.append("Focus on maintaining muscle mass and bone density")
        elif age < 25:
            recommendations.append("Establish healthy lifestyle habits early")
        
        return recommendations

    def calculate_calories_needed(self, weight: float, height: float, age: int, gender: str, activity: str, system: str = "metric") -> Dict[str, int]:
        """Calculate daily calorie needs using Mifflin-St Jeor equation."""
        if system == "imperial":
            weight_kg = weight / 2.205
            height_cm = height * 2.54
        else:
            weight_kg = weight
            height_cm = height * 100
        
        # Basal Metabolic Rate
        if gender.lower() == "male":
            bmr = 88.362 + (13.397 * weight_kg) + (4.799 * height_cm) - (5.677 * age)
        else:
            bmr = 447.593 + (9.247 * weight_kg) + (3.098 * height_cm) - (4.330 * age)
        
        # Activity multipliers
        activity_multipliers = {
            "sedentary": 1.2,
            "light": 1.375,
            "moderate": 1.55,
            "active": 1.725,
            "very_active": 1.9
        }
        
        multiplier = activity_multipliers.get(activity.lower(), 1.2)
        maintenance = int(bmr * multiplier)
        
        return {
            "maintenance": maintenance,
            "weight_loss": maintenance - 500,
            "weight_gain": maintenance + 500
        }

    def _load_history(self) -> List[Dict]:
        """Load BMI history from file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []

    def _save_history(self):
        """Save BMI history to file."""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(self.history, f, indent=2)
        except:
            print("Warning: Could not save history to file.")

    def add_to_history(self, weight: float, height: float, bmi: float, category: str, 
                      age: int, gender: str, system: str):
        """Add current calculation to history."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "weight": weight,
            "height": height,
            "bmi": round(bmi, 1),
            "category": category,
            "age": age,
            "gender": gender,
            "system": system
        }
        self.history.append(entry)
        self._save_history()

    def show_history(self):
        """Display BMI history with trends."""
        if not self.history:
            print("No history available.")
            return
        
        print("\n=== BMI History ===")
        print(f"{'Date':<12} {'BMI':<6} {'Category':<20} {'Trend':<6}")
        print("-" * 50)
        
        for i, entry in enumerate(self.history[-10:]):  # Show last 10 entries
            date = entry['timestamp'][:10]
            bmi = entry['bmi']
            category = entry['category']
            
            trend = ""
            if i > 0:
                prev_bmi = self.history[-(10-i+1)]['bmi']
                if bmi > prev_bmi:
                    trend = "↑"
                elif bmi < prev_bmi:
                    trend = "↓"
                else:
                    trend = "→"
            
            print(f"{date:<12} {bmi:<6} {category:<20} {trend:<6}")

    def show_statistics(self):
        """Show BMI statistics and trends."""
        if len(self.history) < 2:
            print("Need at least 2 entries for statistics.")
            return
        
        bmis = [entry['bmi'] for entry in self.history]
        print(f"\n=== Statistics ===")
        print(f"Total entries: {len(self.history)}")
        print(f"Average BMI: {sum(bmis) / len(bmis):.1f}")
        print(f"Lowest BMI: {min(bmis):.1f}")
        print(f"Highest BMI: {max(bmis):.1f}")
        print(f"Latest BMI: {bmis[-1]:.1f}")
        print(f"Change from first: {bmis[-1] - bmis[0]:+.1f}")

    def _ask_float(self, prompt: str) -> float:
        """Get validated float input."""
        while True:
            try:
                value = float(input(prompt).strip())
                if value <= 0:
                    print("Please enter a number greater than 0.")
                    continue
                return value
            except ValueError:
                print("Invalid number. Try again.")

    def _ask_int(self, prompt: str, min_val: int = 1, max_val: int = 150) -> int:
        """Get validated integer input."""
        while True:
            try:
                value = int(input(prompt).strip())
                if min_val <= value <= max_val:
                    return value
                print(f"Please enter a number between {min_val} and {max_val}.")
            except ValueError:
                print("Invalid number. Try again.")

    def _metric_flow(self) -> Tuple[float, float, str]:
        """Handle metric input flow."""
        print("\nMetric selected (kg, cm/m).")
        choice = input("Height unit? (m/cm) [cm]: ").strip().lower() or "cm"
        if choice == "m":
            h = self._ask_float("Enter height in meters (e.g., 1.75): ")
        elif choice == "cm":
            h_cm = self._ask_float("Enter height in centimeters (e.g., 175): ")
            h = h_cm / 100.0
        else:
            print("Unknown height unit, defaulting to centimeters.")
            h_cm = self._ask_float("Enter height in centimeters (e.g., 175): ")
            h = h_cm / 100.0
        w = self._ask_float("Enter weight in kilograms (e.g., 70): ")
        return w, h, "metric"

    def _imperial_flow(self) -> Tuple[float, float, str]:
        """Handle imperial input flow."""
        print("\nImperial selected (lb, ft+in/in).")
        mode = input("Height input method? (ft/in or in) [ft/in]: ").strip().lower() or "ft/in"
        if mode == "in":
            h_in = self._ask_float("Enter height in inches (e.g., 69): ")
        else:
            ft = self._ask_float("Feet (e.g., 5): ")
            inch = self._ask_float("Inches (e.g., 9): ")
            h_in = ft * 12 + inch
        w_lb = self._ask_float("Enter weight in pounds (e.g., 154): ")
        return w_lb, h_in, "imperial"

    def main_menu(self):
        """Display main menu and handle user choice."""
        while True:
            print("\n=== Advanced BMI Calculator ===")
            print("1. Calculate BMI")
            print("2. View BMI History")
            print("3. View Statistics")
            print("4. Exit")
            
            choice = input("\nSelect option (1-4): ").strip()
            
            if choice == "1":
                self.calculate_bmi_flow()
            elif choice == "2":
                self.show_history()
            elif choice == "3":
                self.show_statistics()
            elif choice == "4":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please try again.")

    def calculate_bmi_flow(self):
        """Main BMI calculation flow with enhanced features."""
        print("\n=== BMI Calculation ===")
        
        # Get personal information
        age = self._ask_int("Enter your age (10-150): ", 10, 150)
        gender = input("Enter gender (M/F): ").strip().lower()
        if gender not in ['m', 'f', 'male', 'female']:
            gender = 'm'
        gender = 'male' if gender.startswith('m') else 'female'
        
        # Get measurements
        system = input("Choose system: (M)etric or (I)mperial? [M]: ").strip().lower() or "m"
        if system.startswith("m"):
            w, h, sys = self._metric_flow()
        else:
            w, h, sys = self._imperial_flow()

        try:
            # Calculate BMI
            bmi = self.calculate_bmi(w, h, sys)
            category = self.bmi_category(bmi)
            
            # Calculate additional metrics
            ideal_weights = self.calculate_ideal_weight(h, gender, sys)
            body_fat = self.estimate_body_fat(bmi, age, gender)
            
            # Get activity level for calorie calculation
            print("\nActivity levels:")
            print("1. Sedentary (little/no exercise)")
            print("2. Light (light exercise 1-3 days/week)")
            print("3. Moderate (moderate exercise 3-5 days/week)")
            print("4. Active (hard exercise 6-7 days/week)")
            print("5. Very Active (very hard exercise, physical job)")
            
            activity_map = {
                "1": "sedentary", "2": "light", "3": "moderate", 
                "4": "active", "5": "very_active"
            }
            
            activity_choice = input("Select activity level (1-5) [1]: ").strip() or "1"
            activity = activity_map.get(activity_choice, "sedentary")
            
            calories = self.calculate_calories_needed(w, h, age, gender, activity, sys)
            recommendations = self.get_health_recommendations(bmi, category, age)
            
            # Display comprehensive results
            print("\n" + "="*50)
            print("               DETAILED RESULTS")
            print("="*50)
            
            print(f"\n📊 BMI Information:")
            print(f"   BMI: {bmi:.1f}")
            print(f"   Category: {category}")
            print(f"   Body Fat Estimate: {body_fat:.1f}%")
            
            print(f"\n⚖️  Ideal Weight Ranges ({sys}):")
            unit = "kg" if sys == "metric" else "lbs"
            print(f"   Robinson Formula: {ideal_weights['robinson']:.1f} {unit}")
            print(f"   Miller Formula: {ideal_weights['miller']:.1f} {unit}")
            print(f"   BMI-based (22): {ideal_weights['bmi_based']:.1f} {unit}")
            print(f"   Average: {ideal_weights['average']:.1f} {unit}")
            
            print(f"\n🔥 Daily Calorie Needs:")
            print(f"   Maintenance: {calories['maintenance']} calories")
            print(f"   Weight Loss: {calories['weight_loss']} calories")
            print(f"   Weight Gain: {calories['weight_gain']} calories")
            
            print(f"\n💡 Health Recommendations:")
            for i, rec in enumerate(recommendations, 1):
                print(f"   {i}. {rec}")
            
            # Save to history
            save_choice = input(f"\nSave this calculation to history? (y/n) [y]: ").strip().lower() or "y"
            if save_choice == "y":
                self.add_to_history(w, h, bmi, category, age, gender, sys)
                print("✅ Saved to history!")
            
        except ValueError as e:
            print(f"Error: {e}")

def main():
    """Main function to run the BMI calculator."""
    calculator = BMICalculator()
    calculator.main_menu()

if __name__ == "__main__":
    main()